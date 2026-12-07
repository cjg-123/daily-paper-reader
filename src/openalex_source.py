import json
import os
import re
import time
from pathlib import Path
from datetime import datetime, timedelta, timezone

import requests

from source_config import load_config_with_source_migration
from subscription_plan import build_pipeline_inputs
from paper_dedupe import deduplicate_papers


ROOT_DIR = Path(__file__).resolve().parent.parent
API_URL = "https://api.openalex.org/works"

# 每个检索词最多召回的论文数量
PER_QUERY = 25

# 每个主题最多保留的候选论文数量
MAX_PAPERS_PER_PROFILE = 150


def restore_abstract(inverted_index):
    """将 OpenAlex 倒排索引还原为英文摘要。"""

    if not isinstance(inverted_index, dict):
        return ""

    words = []

    for word, positions in inverted_index.items():
        if not isinstance(positions, list):
            continue
        for position in positions:
            if isinstance(position, int) and position >= 0:
                words.append((position, word))

    words.sort(key=lambda x: x[0])

    return " ".join(word for _, word in words)


def convert_paper(work):
    """将 OpenAlex 数据转换为原项目论文格式。"""

    openalex_id = (work.get("id") or "").split("/")[-1]

    primary_location = work.get("primary_location") or {}
    source = primary_location.get("source") or {}
    best_oa = work.get("best_oa_location") or {}

    authors = []

    for item in work.get("authorships") or []:
        name = (item.get("author") or {}).get("display_name")

        if name:
            authors.append(name)

    doi = work.get("doi") or ""

    link = (
        doi
        or primary_location.get("landing_page_url")
        or work.get("id")
        or ""
    )

    pdf_url = best_oa.get("pdf_url") if best_oa.get("is_oa") else ""

    if not pdf_url:
        for location in work.get("locations") or []:
            if location.get("is_oa") and location.get("pdf_url"):
                pdf_url = location["pdf_url"]
                break

    return {
        "id": f"openalex-{openalex_id}",
        "source": "openalex",
        "title": work.get("title") or "",
        "abstract": restore_abstract(
            work.get("abstract_inverted_index")
        ),
        "authors": authors,
        "published": work.get("publication_date") or "",
        "primary_category": source.get("display_name") or "",
        "categories": [],
        "journal": source.get("display_name") or "",
        "doi": doi,
        "link": link,
        "official_link": link,
        "pdf_url": pdf_url,
        "is_oa": bool((work.get("open_access") or {}).get("is_oa") or pdf_url),
    }


def search_openalex(query, start_date, end_date, session):
    """检索指定日期范围内的论文。"""

    params = {
        "search": query,
        "filter": (
            f"from_publication_date:{start_date},"
            f"to_publication_date:{end_date},"
            "type:article|review,"
            "is_retracted:false"
        ),
        "per_page": PER_QUERY,
        "sort": "relevance_score:desc",
    }

    for attempt in range(3):
        try:
            response = session.get(API_URL, params=params, timeout=30)
            response.raise_for_status()
            results = response.json().get("results")
            if not isinstance(results, list):
                raise ValueError("OpenAlex results must be a list")
            return results
        except (requests.RequestException, ValueError) as exc:
            status = getattr(getattr(exc, "response", None), "status_code", None)
            if attempt == 2 or (status is not None and status != 429 and status < 500):
                raise
            time.sleep(2 ** attempt)


def fetch_openalex(days=None):
    """读取已启用主题并获取 OpenAlex 候选论文。"""

    config = load_config_with_source_migration(
        os.getenv("DPR_CONFIG_FILE") or str(ROOT_DIR / "config.yaml"),
        write_back=False
    )

    plan = build_pipeline_inputs(config)

    queries_by_tag = {}

    all_queries = (
        plan.get("bm25_queries", [])
        + plan.get("embedding_queries", [])
    )

    for item in all_queries:

        if "openalex" not in item.get("paper_sources", []):
            continue

        tag = item.get("tag") or "default"
        query = str(item.get("query_text") or "").strip()

        if query:
            queries_by_tag.setdefault(tag, [])

            if query not in queries_by_tag[tag]:
                queries_by_tag[tag].append(query)

    if not queries_by_tag:
        print("[OpenAlex] 没有启用 OpenAlex 的科研主题")
        return None

    if days is None:
        days = int(
            config.get("arxiv_paper_setting", {})
            .get("days_window", 10)
        )

    run_date = os.getenv(
        "DPR_RUN_DATE",
        datetime.now(timezone.utc).strftime("%Y%m%d")
    )

    end_date = datetime.strptime(
        run_date[-8:], "%Y%m%d"
    ).date()

    days = max(1, int(days))
    start_date = end_date - timedelta(days=days - 1)
    if re.fullmatch(r"\d{8}-\d{8}", run_date):
        start_date = datetime.strptime(run_date[:8], "%Y%m%d").date()

    session = requests.Session()

    api_key = os.getenv("OPENALEX_API_KEY")
    session.headers.update({
        "User-Agent": "daily-paper-reader-openalex/1.0"
    })
    if api_key:
        session.headers["Authorization"] = f"Bearer {api_key}"
    else:
        print("[OpenAlex][WARN] 未配置 OPENALEX_API_KEY，跳过 OpenAlex")

    all_papers = {}

    try:
        for tag, queries in queries_by_tag.items():

            profile_papers = {}

            print(f"[OpenAlex] 当前主题：{tag}")

            for query in queries if api_key else []:

                print(f"[OpenAlex] 检索：{query}")

                try:
                    works = search_openalex(query, start_date.isoformat(), end_date.isoformat(), session)
                except (requests.RequestException, ValueError):
                    # 不记录异常 URL/响应体，避免泄漏凭据；其他查询和来源继续运行。
                    print(f"[OpenAlex][WARN] 主题 {tag} 的查询失败，继续处理")
                    continue

                for work in works:

                    if not isinstance(work, dict):
                        continue
                    try:
                        paper = convert_paper(work)
                    except (AttributeError, TypeError, ValueError):
                        continue

                    # 摘要用于本地排序和无全文论文的速读
                    if not paper["title"] or not paper["abstract"] or not re.fullmatch(r"openalex-W\d+", paper["id"]):
                        continue

                    unique_key = re.sub(r"^(?:https?://(?:dx\.)?doi\.org/|doi:)", "", paper["doi"].strip(), flags=re.I).lower() or paper["id"]

                    profile_papers[unique_key] = paper

            selected = list(profile_papers.items())[
                :MAX_PAPERS_PER_PROFILE
            ]

            all_papers.update(dict(selected))

            print(
                f"[OpenAlex] 主题 {tag} "
                f"获得 {len(selected)} 篇候选论文"
            )

    finally:
        session.close()
    raw_dir = ROOT_DIR / "archive" / run_date / "raw"
    raw_dir.mkdir(parents=True, exist_ok=True)

    output_path = raw_dir / "openalex_candidates.json"

    temp_path = output_path.with_suffix(".tmp")
    with temp_path.open("w", encoding="utf-8") as f:
        json.dump(
            deduplicate_papers(list(all_papers.values()))["papers"],
            f,
            ensure_ascii=False,
            indent=2
        )
    temp_path.replace(output_path)

    # 原项目后续阶段需要统一的主输入文件
    arxiv_path = raw_dir / f"arxiv_papers_{run_date}.json"

    if not arxiv_path.exists():
        arxiv_path.write_text("[]", encoding="utf-8")

    print(f"[OpenAlex] 共获得 {len(all_papers)} 篇候选论文")
    print(f"[OpenAlex] 保存路径：{output_path}")

    return output_path


if __name__ == "__main__":
    fetch_openalex()
