import json
import os
from pathlib import Path
from datetime import datetime, timedelta, timezone

import requests

from source_config import load_config_with_source_migration
from subscription_plan import build_pipeline_inputs


ROOT_DIR = Path(__file__).resolve().parent.parent
API_URL = "https://api.openalex.org/works"

# 每个检索词最多召回的论文数量
PER_QUERY = 25

# 每个主题最多使用的检索词数量
MAX_QUERIES_PER_PROFILE = 8

# 每个主题最多保留的候选论文数量
MAX_PAPERS_PER_PROFILE = 150


def restore_abstract(inverted_index):
    """将 OpenAlex 倒排索引还原为英文摘要。"""

    if not inverted_index:
        return ""

    words = []

    for word, positions in inverted_index.items():
        for position in positions:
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

    pdf_url = best_oa.get("pdf_url") or ""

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

    response = session.get(
        API_URL,
        params=params,
        timeout=60
    )

    response.raise_for_status()

    return response.json().get("results") or []


def fetch_openalex(days=None):
    """读取已启用主题并获取 OpenAlex 候选论文。"""

    config = load_config_with_source_migration(
        str(ROOT_DIR / "config.yaml"),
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

    api_key = os.getenv("OPENALEX_API_KEY")

    if not api_key:
        raise RuntimeError("未配置 OPENALEX_API_KEY")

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

    start_date = end_date - timedelta(days=days - 1)

    session = requests.Session()

    session.headers.update({
        "Authorization": f"Bearer {api_key}",
        "User-Agent": "daily-paper-reader-openalex/1.0"
    })

    all_papers = {}

    for tag, queries in queries_by_tag.items():

        profile_papers = {}

        print(f"[OpenAlex] 当前主题：{tag}")

        for query in queries[:MAX_QUERIES_PER_PROFILE]:

            print(f"[OpenAlex] 检索：{query}")

            works = search_openalex(
                query,
                start_date.isoformat(),
                end_date.isoformat(),
                session
            )

            for work in works:

                paper = convert_paper(work)

                # 第一版仅保留具有标题和摘要的论文
                if not paper["title"] or not paper["abstract"]:
                    continue

                unique_key = (
                    paper["doi"].lower()
                    or paper["id"]
                )

                profile_papers[unique_key] = paper

            if len(profile_papers) >= MAX_PAPERS_PER_PROFILE:
                break

        selected = list(profile_papers.items())[
            :MAX_PAPERS_PER_PROFILE
        ]

        all_papers.update(dict(selected))

        print(
            f"[OpenAlex] 主题 {tag} "
            f"获得 {len(selected)} 篇候选论文"
        )

    raw_dir = ROOT_DIR / "archive" / run_date / "raw"
    raw_dir.mkdir(parents=True, exist_ok=True)

    output_path = raw_dir / "openalex_candidates.json"

    with output_path.open("w", encoding="utf-8") as f:
        json.dump(
            list(all_papers.values()),
            f,
            ensure_ascii=False,
            indent=2
        )

    # 原项目后续阶段需要统一的主输入文件
    arxiv_path = raw_dir / f"arxiv_papers_{run_date}.json"

    if not arxiv_path.exists():
        arxiv_path.write_text("[]", encoding="utf-8")

    print(f"[OpenAlex] 共获得 {len(all_papers)} 篇候选论文")
    print(f"[OpenAlex] 保存路径：{output_path}")

    return output_path


if __name__ == "__main__":
    fetch_openalex()
