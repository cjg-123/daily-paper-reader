---
title: Mitigating downstream thermal stress and hydropeaking through reservoir operation in Alpine systems
title_zh: 通过水库调度缓解高山系统下游热胁迫与水文峰化
authors: "Maria Elena Alfano, Davide Poggi, Laura Savoldi, Marta Zaniolo"
date: 2026-12-03
pdf: "https://iopscience.iop.org/article/10.1088/1748-9326/aec4f4/pdf"
tags: ["query:hydropeaking"]
score: 9.0
evidence: 水库调度明确缓解水力调峰与下游热应激
tldr: 针对多目标水库调度常简化环境影响的不足，该研究在阿尔卑斯山区水库优化中把水力调峰和下游水温作为显式目标，以缓解流量骤变和热应激对河流生态系统的胁迫。研究改进了环境影响的表征方法，并展示调度方案可在发电供水与生态保护之间权衡。结果为水电调峰的减缓措施和河流生态调度提供可操作框架。研究强调将短时水文与热力扰动纳入优化目标的重要性。
source: openalex
selection_source: fresh_fetch
id: openalex-W7237037831
doi: "https://doi.org/10.1088/1748-9326/aec4f4"
journal: Environmental Research Letters
official_link: "https://doi.org/10.1088/1748-9326/aec4f4"
motivation: 现有多目标水库调度常简化环境影响，水力调峰和下游水温等关键生态胁迫未被作为显式目标。
method: 在阿尔卑斯山区水库多目标优化中显式表征水力调峰与下游水温，并改进环境影响目标函数。
result: 优化框架可同时权衡发电供水与生态需求，生成缓解热应激和流量波动的调度方案。
conclusion: 将短时水文与热力扰动纳入水库调度，可为水电调峰的生态减缓提供可操作框架。
---

## 摘要
多目标水库优化在管理敏感山区环境中的水资源短缺及日益增加的水文输入不确定性方面发挥着关键作用。现有用于多目标调度的计算框架虽能有效平衡水电发电与供水等传统竞争性用水目标，但往往对环境影响进行了简化表征。特别是，由调度引起的流量情势改变（水文峰化）与下游水质（尤其是水温）变化，尽管是高山河流生态系统最关键的压力源之一，却很少作为明确目标纳入。在本研究中，我们通过将经典逐小时质量平衡与基于物理的能量平衡相耦合，显式解析水库引起的水温变化，从而推进水库调度框架中对环境影响的表征。我们通过进化多目标直接策略搜索，设计旨在最小化热胁迫与水文峰化、并最大化水电收益与灌溉可靠性的水库调度策略。将该框架应用于意大利大帕拉迪索国家公园的切雷索莱水库，生成了平衡四个目标的帕累托前沿。随着降低水文峰化和热胁迫这两个目标接近其最小值，其收益代价急剧上升；而在前沿的其余部分，三个非经济目标之间耦合较松，可以共同改善。最有效的策略通过提前冬季泄降并管理夏季蓄水水平以缓冲季节性分层周期来缓解热胁迫，从而以适度的水电收益代价实现热扰动的显著降低。相对于历史调度，收益在基线值1%以内的策略可将灌溉缺水量、热胁迫和水文峰化分别降低最多63%、32%和33%。因此，考虑生态系统的调度可以在保持经济价值的同时减少多种压力源，该方法可在其他面临气候压力的高山系统中进行检验。

## Abstract
Multi-objective reservoir optimization plays a key role in managing water scarcity and growing uncertainty in hydrological inputs in sensitive mountain environments. While existing computational frameworks for multi-objective operation are effective in balancing traditional competing uses such as hydropower production and water supply, they often provide a simplified representation of environmental impacts. In particular, operationally driven alterations of flow regimes (hydropeaking) and downstream water quality, especially water temperature, are rarely incorporated as explicit objectives, despite representing some of the most critical stressors on Alpine riverine ecosystems. In this work, we advance the representation of environmental impacts in reservoir operation frameworks by coupling a classic hourly mass balance with a physically based energy balance, which explicitly resolves reservoir-induced water temperature alterations. We design reservoir operating policies that seek to minimize thermal stress and hydropeaking, and maximize hydropower revenue and irrigation reliability through evolutionary multi-objective direct policy search. Applied to the Ceresole reservoir in Gran Paradiso National Park (Italy), the framework generates a Pareto front that balances the four objectives. The revenue cost of reducing hydropeaking and thermal stress grows steeply as the two objectives approach their minima, while in the rest of the front the three non-economic objectives are loosely coupled and can be improved together. The most effective strategies mitigate thermal stress by advancing winter drawdown and managing summer storage levels to buffer the seasonal stratification cycle, achieving a substantial reduction in thermal alteration at a modest cost to hydropower revenue. Relative to the historical operation, policies with revenue within 1% of the baseline value reduce irrigation deficit, thermal stress and hydropeaking by up to 63%, 32% and 33%. Ecosystem-aware operation can therefore reduce several stressors while preserving economic value, an approach that can be tested in other Alpine systems under climate pressure.