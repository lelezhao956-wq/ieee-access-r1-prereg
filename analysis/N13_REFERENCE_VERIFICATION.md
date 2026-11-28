# N13 参考文献核实（2026-11-28，官方页面逐条读取）

| 文献 | 正式发表信息 | 核实来源（原文摘录） | 对稿件的影响 |
|---|---|---|---|
| [11] B. Zhang, B. Haddow, A. Birch, "Prompting Large Language Model for Machine Translation: A Case Study" | **ICML 2023**，Proceedings of the 40th International Conference on Machine Learning, PMLR vol. 202, pp. 41092–41110（PMLR id pmlr-v202-zhang23m；无 DOI，arXiv DOI 10.48550/arXiv.2301.07069 只对应预印本） | https://proceedings.mlr.press/v202/zhang23m.html："Proceedings of the 40th International Conference on Machine Learning, PMLR 202:41092-41110, 2023."；arXiv 页面没有 journal-ref | 稿件现在引用的是 arXiv 预印本，应改为 ICML 2023 正式版。论文研究的是**用 prompt 让 LLM 做翻译**（GLM-130B），不是翻译评估——证实 F-8，需改写稿件中对它的描述 |
| Freitag et al. 2022 | M. Freitag, R. Rei, N. Mathur, C.-k. Lo, C. Stewart, E. Avramidis, T. Kocmi, G. Foster, A. Lavie, A. F. T. Martins, "Results of WMT22 Metrics Shared Task: Stop Using BLEU – Neural Metrics Are Better and More Robust," Proc. Seventh Conference on Machine Translation (WMT), Abu Dhabi, ACL, 2022, pp. 46–68, doi:10.18653/v1/2022.wmt-1.2 | https://aclanthology.org/2022.wmt-1.2/："Pages: 46–68"；"DOI: 10.18653/v1/2022.wmt-1.2" | 新增引用（R1-Q4；IV-A 数据来源） |
| Kocmi & Federmann 2023（GEMBA-MQM） | T. Kocmi, C. Federmann, "GEMBA-MQM: Detecting Translation Quality Error Spans with GPT-4," Proc. Eighth Conference on Machine Translation (WMT), Singapore, ACL, 2023, pp. 768–775, doi:10.18653/v1/2023.wmt-1.64 | https://aclanthology.org/2023.wmt-1.64/："Pages: 768–775"；"DOI: 10.18653/v1/2023.wmt-1.64" | 新增引用（实验 E 移植的就是这篇的方法） |
| Kocmi & Federmann 2023（GEMBA，另一篇） | "Large Language Models Are State-of-the-Art Evaluators of Translation Quality," Proc. 24th Annual Conference of the EAMT, Tampere, 2023, pp. 193–203（ACL Anthology 2023.eamt-1.19，无 DOI） | https://aclanthology.org/2023.eamt-1.19/："Pages: 193–203" | 两篇同年同作者，引用时注意区分；实验 E 用的是 GEMBA-MQM（WMT 2023） |

未在本轮核实：R3 第 10 部分 S5（全部参考文献逐条核实，含 G-Eval 0.514、HypoEval 11.86% 等具体数字）——R3 规定在"改稿前"完成，不属于阶段 8 的分析清单。
