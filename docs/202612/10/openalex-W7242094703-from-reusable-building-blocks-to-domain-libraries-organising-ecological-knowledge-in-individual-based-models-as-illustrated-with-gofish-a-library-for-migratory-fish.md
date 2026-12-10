---
title: "From reusable building blocks to domain libraries: Organising ecological knowledge in individual-based models, as illustrated with GoFish, a library for migratory fish"
title_zh: 从可复用构建模块到领域库：在基于个体的模型中组织生态学知识——以洄游鱼类库 GoFish 为例
authors: "Vanessa M. Quintana, Kimberly D. Huguenard, Kaylyn Zipp, Joseph Dello Russo, Todd M. Swannack"
date: 2026-12-02
pdf: "https://ibe.pensoft.net/article/215163/download/pdf/"
tags: ["query:fish-habitat"]
score: 6.0
evidence: 面向迁徙鱼类生态的个体模型领域库
tldr: 针对个体模型多为一次性单体、行为规则难以复用的问题，文章提出将生态过程封装为可复用构建块，并进一步组织为领域库，以GoFish迁徙鱼类库为例展示如何组合成完整模型。该框架有助于整合鱼类生活史、行为与迁移过程，提升模型的可重复性和跨应用复用。虽然不直接开展水动力栖息地模拟，但可为鱼类行为与洄游通道建模提供方法基础。
source: openalex
selection_source: fresh_fetch
id: openalex-W7242094703
doi: "https://doi.org/10.3897/ibe.2.215163"
journal: Individual-based Ecology
official_link: "https://doi.org/10.3897/ibe.2.215163"
figures_json: "[{\"url\": \"assets/figures/openalex/openalex-w7242094703/fig-001.webp\", \"caption\": \"\", \"page\": 3, \"index\": 1, \"width\": 2469, \"height\": 834}]"
motivation: 解决个体模型生态知识难以复用、模型重复建设的问题。
method: 提出可复用构建块和领域库的组织方式，并以GoFish迁徙鱼类库为例说明模型组合。
result: 形成可独立记录、实现和测试的生态过程模块，支持构建完整鱼类个体模型。
conclusion: 促进鱼类个体生态模型的知识复用，为行为和洄游建模提供框架。
---

## 摘要
基于个体的模型（IBMs）凝聚了数十年的生态学理论与领域专业知识，但这些知识很少被复用，因为模型通常被构建为针对特定问题的单体式模型，行为规则被嵌入项目专用代码中。可复用构建模块（RBBs）通过使生态过程可独立记录、实现和测试以便跨应用复用来解决这一问题。基于个体的生态学的下一步是将相关 RBB 组织成领域库，在保持其科学独立性的同时，为组合提供共享约定。领域库可以连接单个 RBB、完整模型和社区存储库，使生态学知识能够跨应用积累。我们将领域定义为一个库旨在解释的核心现象，该现象包含于库旨在研究的系统之中。我们以 GoFish 为例说明这一概念，这是一个行为库，旨在解释河口洄游鱼类的甲基汞暴露，并通过参与式工作坊共同开发。基于这一经验，我们推导出一系列步骤，建模者可遵循这些步骤为其自身系统构建领域库。GoFish 通过共享变量模式、有文档记录的读写接口、基于依赖关系的调度规则以及专家对兼容性的判断来协调十二个 RBB，自发布以来已被下载超过 600 次。

## Abstract
Individual-based models (IBMs) encode decades of ecological theory and domain expertise, but this knowledge is rarely reused because models are typically built as question-specific monoliths that leave behavioural rules embedded in project-specific code. Reusable Building Blocks (RBBs) address this by making ecological processes independently documented, implemented and tested for reuse across applications. The next step in individual-based ecology is to organise related RBBs into domain libraries that preserve their scientific independence, while providing the shared conventions for composition. Domain libraries can connect individual RBBs, complete models and community repositories, allowing ecological knowledge to accumulate across applications. We define a domain as the focal phenomenon a library is built to explain, contained within the system in which it is built to study. We illustrate the concept with GoFish, a behavioural library built to explain methylmercury exposure in migratory fish in estuaries, co-developed through a participatory workshop. From this experience, we derive a sequence of steps that modellers can follow to build domain libraries for their own systems. GoFish coordinates twelve RBBs through a shared variable schema, documented read–write interfaces, dependency-based scheduling rules and expert judgement of compatibility and has been downloaded over 600 times since its release.