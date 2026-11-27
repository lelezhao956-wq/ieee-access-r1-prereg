"""
D1-D4 dimension instruction text.

VERBATIM copy from 7.19-four_d_pof.py (SemanticAttribution, PromptRouting,
CulturalMapping, ContextualGrounding, DIMENSIONS). No wording changed.
"""
from __future__ import annotations


class SemanticAttribution:
    """D1 语义归因：评价标准锚定在语言学证据上"""
    name = "semantic_attribution"
    label_cn = "语义归因"

    @staticmethod
    def instruction() -> str:
        return (
            "【语义归因 Semantic Attribution】\n"
            "1) 对照源文与译文，指出是否存在语义遗漏（信息丢失的具体成分）；\n"
            "2) 找出误译或错误的词汇/短语；\n"
            "3) 判断译文是否准确传达了源文的隐含意义，尤其涉及源语言文化背景时；\n"
            "4) 检查一词多义的处理是否符合上下文；\n"
            "5) 检查目标语言的语法结构是否造成语义歧义。"
        )


class PromptRouting:
    """D2 提示路由：评估流程/步骤如何被组织"""
    name = "prompt_routing"
    label_cn = "提示路由"

    @staticmethod
    def instruction() -> str:
        return (
            "【提示路由 Prompt Routing】按以下步骤组织你的评估过程：\n"
            "1) 先标出源文中的关键术语，并说明其译法是否恰当；\n"
            "2) 评估译文是否准确传达源文含义；\n"
            "3) 按错误类型（误译、语义丢失等）分别给出反馈；\n"
            "4) 检查段落结构是否清楚传达源文意思；\n"
            "5) 分阶段给出反馈：先语法，再准确性，最后整体一致性。"
        )


class CulturalMapping:
    """D3 文化映射：规范敏感、跨语言的约束如何被编码"""
    name = "cultural_mapping"
    label_cn = "文化映射"

    @staticmethod
    def instruction() -> str:
        return (
            "【文化映射 Cultural Mapping】\n"
            "1) 识别译文中涉及的文化习语或特定表达，并说明该译法的理由；\n"
            "2) 判断译文是否考虑了目标文化的背景知识并做出恰当调整；\n"
            "3) 评估跨文化适应情况，尤其在跨语言文化冲突处；\n"
            "4) 检查译文是否符合目标文化的表达规范；\n"
            "5) 分析目标文化背景对译文处理方式的影响，尤其在文化冲突或歧义之处。"
        )


class ContextualGrounding:
    """D4 语境锚定：判断锚定在话语/任务层面的语境上"""
    name = "contextual_grounding"
    label_cn = "语境锚定"

    @staticmethod
    def instruction() -> str:
        return (
            "【语境锚定 Contextual Grounding】\n"
            "1) 判断译文是否适配任务背景，尤其是专业术语或领域知识；\n"
            "2) 判断译文是否适配目标文化的语言风格（本地文化、历史或社会背景）；\n"
            "3) 检查译文在处理复杂文化/语境要素时是否前后一致；\n"
            "4) 判断是否提供了足够的背景信息帮助读者理解源文细节；\n"
            "5) 判断译文是否满足目标语言在学术或专业领域的语境要求。"
        )


DIMENSIONS = [SemanticAttribution, PromptRouting, CulturalMapping, ContextualGrounding]
