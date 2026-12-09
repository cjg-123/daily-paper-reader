---
title: Mitigating downstream thermal stress and hydropeaking through reservoir operation in Alpine systems
title_zh: 通过水库调度缓解阿尔卑斯山系下游热胁迫与水文调峰（hydropeaking）
authors: "Maria Elena Alfano, Davide Poggi, Laura Savoldi, Marta Zaniolo"
date: 2026-12-03
pdf: "https://iopscience.iop.org/article/10.1088/1748-9326/aec4f4/pdf"
tags: ["query:hydropeaking"]
score: 8.0
evidence: 将水力调峰与下游水温显式纳入水库调度目标以实施减缓
tldr: 现有多目标水库调度框架对水力调峰与下游水温等环境影响刻画过于简化，难以支撑河流生态保护需求。本研究将调峰引起的流量波动与下游水温显式纳入多目标调度优化，权衡发电供水与生态目标。结果表明该框架可量化并缓解阿尔卑斯山区河流的热胁迫与调峰压力。研究为水库生态调度与水力调峰减缓措施提供了可操作工具。
source: openalex
selection_source: fresh_fetch
id: openalex-W7237037831
doi: "https://doi.org/10.1088/1748-9326/aec4f4"
journal: Environmental Research Letters
official_link: "https://doi.org/10.1088/1748-9326/aec4f4"
motivation: 现有水库多目标调度框架对水力调峰与下游水温等环境影响刻画过于简化，制约生态保护。
method: 构建将调峰流量波动与下游水温作为显式目标的多目标水库调度优化方法。
result: 该框架可在发电供水与生态目标间权衡，量化并缓解热胁迫与调峰影响。
conclusion: 为山区河流水力调峰与热胁迫的生态调度减缓提供可操作工具。
---

## 摘要
多目标水库优化在管理敏感山区环境中的水资源短缺及水文输入日益增长的不确定性方面发挥着关键作用。尽管现有多目标调度计算框架能够有效平衡水电生产与供水等传统竞争性用水目标，但往往对环境影响的表征较为简化。特别是，由调度运行引起的流态改变（水文调峰，hydropeaking）以及下游水质（尤其是水温）变化，尽管是阿尔卑斯河流生态系统最关键的压力源之一，却很少被作为明确目标纳入。在本研究中，我们将经典逐小时质量平衡与基于物理的能量平衡相耦合，从而显式解析水库引起的水温变化，提升了水库调度框架中对环境影响的表征能力。我们通过进化式多目标直接策略搜索设计水库运行策略，力求最小化热胁迫与水文调峰，并最大化水电收益与灌溉可靠性。将该框架应用于意大利大帕拉迪索国家公园（Gran Paradiso National Park）的Ceresole水库，生成了平衡四个目标的帕累托前沿。随着水文调峰和热胁迫这两个目标接近其最小值，降低二者的收益成本急剧上升；而在前沿的其余部分，三个非经济目标之间耦合较弱，可以协同改善。最有效的策略通过提前冬季水位消落并调控夏季蓄水水平以缓冲季节性分层循环来缓解热胁迫，从而以适度的水电收益成本实现热改变的大幅降低。相对于历史运行方式，收益在基准值1%以内的策略可将灌溉缺水量、热胁迫和水文调峰分别最多降低63%、32%和33%。因此，考虑生态系统的调度能够在保持经济价值的同时减少多种压力源，该方法可在其他面临气候压力的阿尔卑斯山系中进行检验。

## Abstract
Multi-objective reservoir optimization plays a key role in managing water scarcity and growing uncertainty in hydrological inputs in sensitive mountain environments. While existing computational frameworks for multi-objective operation are effective in balancing traditional competing uses such as hydropower production and water supply, they often provide a simplified representation of environmental impacts. In particular, operationally driven alterations of flow regimes (hydropeaking) and downstream water quality, especially water temperature, are rarely incorporated as explicit objectives, despite representing some of the most critical stressors on Alpine riverine ecosystems. In this work, we advance the representation of environmental impacts in reservoir operation frameworks by coupling a classic hourly mass balance with a physically based energy balance, which explicitly resolves reservoir-induced water temperature alterations. We design reservoir operating policies that seek to minimize thermal stress and hydropeaking, and maximize hydropower revenue and irrigation reliability through evolutionary multi-objective direct policy search. Applied to the Ceresole reservoir in Gran Paradiso National Park (Italy), the framework generates a Pareto front that balances the four objectives. The revenue cost of reducing hydropeaking and thermal stress grows steeply as the two objectives approach their minima, while in the rest of the front the three non-economic objectives are loosely coupled and can be improved together. The most effective strategies mitigate thermal stress by advancing winter drawdown and managing summer storage levels to buffer the seasonal stratification cycle, achieving a substantial reduction in thermal alteration at a modest cost to hydropower revenue. Relative to the historical operation, policies with revenue within 1% of the baseline value reduce irrigation deficit, thermal stress and hydropeaking by up to 63%, 32% and 33%. Ecosystem-aware operation can therefore reduce several stressors while preserving economic value, an approach that can be tested in other Alpine systems under climate pressure.