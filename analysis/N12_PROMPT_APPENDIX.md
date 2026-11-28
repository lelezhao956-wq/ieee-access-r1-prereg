# N12 prompt 附录（取自锁定的 FROZEN_CONFIG_R1/prompts，{SOURCE}/{TRANSLATION} 为占位符）

每个条件、每个方向实际发送的消息模板。英文版（*_EN）由 Claude Code 翻译，尚待作者审定。GEMBA-MQM 取自 GEMBA a7a7eff（CC BY-SA 4.0）。

## GEMBA-MQM

- kind: gemba；prompt_lang: en；label_mode: direction

### enzh（标签：English → Chinese）

**system**

````text
You are an annotator for the quality of machine translation. Your task is to identify errors and assess the quality of the translation.
````

**user**

````text
English source:
```I do apologise about this, we must gain permission from the account holder to discuss an order with another person, I apologise if this was done previously, however, I would not be able to discuss this with yourself without the account holders permission.```
German translation:
```Ich entschuldige mich dafür, wir müssen die Erlaubnis einholen, um eine Bestellung mit einer anderen Person zu besprechen. Ich entschuldige mich, falls dies zuvor geschehen wäre, aber ohne die Erlaubnis des Kontoinhabers wäre ich nicht in der Lage, dies mit dir involvement.```

Based on the source segment and machine translation surrounded with triple backticks, identify error types in the translation and classify them. The categories of errors are: accuracy (addition, mistranslation, omission, untranslated text), fluency (character encoding, grammar, inconsistency, punctuation, register, spelling), style (awkward), terminology (inappropriate for context, inconsistent use), non-translation, other, or no-error.
Each error is classified as one of three categories: critical, major, and minor. Critical errors inhibit comprehension of the text. Major errors disrupt the flow, but what the text is trying to say is still understandable. Minor errors are technically errors, but do not disrupt the flow or hinder comprehension.
````

**assistant**

````text
Critical:
no-error
Major:
accuracy/mistranslation - "involvement"
accuracy/omission - "the account holder"
Minor:
fluency/grammar - "wäre"
fluency/register - "dir"

````

**user**

````text
English source:
```Talks have resumed in Vienna to try to revive the nuclear pact, with both sides trying to gauge the prospects of success after the latest exchanges in the stop-start negotiations.```
Czech translation:
```Ve Vídni se ve Vídni obnovily rozhovory o oživení jaderného paktu, přičemž obě partaje se snaží posoudit vyhlídky na úspěch po posledních výměnách v jednáních.```

Based on the source segment and machine translation surrounded with triple backticks, identify error types in the translation and classify them. The categories of errors are: accuracy (addition, mistranslation, omission, untranslated text), fluency (character encoding, grammar, inconsistency, punctuation, register, spelling), style (awkward), terminology (inappropriate for context, inconsistent use), non-translation, other, or no-error.
Each error is classified as one of three categories: critical, major, and minor. Critical errors inhibit comprehension of the text. Major errors disrupt the flow, but what the text is trying to say is still understandable. Minor errors are technically errors, but do not disrupt the flow or hinder comprehension.
````

**assistant**

````text
Critical:
no-error
Major:
accuracy/addition - "ve Vídni"
accuracy/omission - "the stop-start"
Minor:
terminology/inappropriate for context - "partaje"

````

**user**

````text
Chinese source:
```大众点评乌鲁木齐家居卖场频道为您提供高铁居然之家地址，电话，营业时间等最新商户信息，找装修公司，就上大众点评```
English translation:
```Urumqi Home Furnishing Store Channel provides you with the latest business information such as the address, telephone number, business hours, etc., of high-speed rail, and find a decoration company, and go to the reviews.```

Based on the source segment and machine translation surrounded with triple backticks, identify error types in the translation and classify them. The categories of errors are: accuracy (addition, mistranslation, omission, untranslated text), fluency (character encoding, grammar, inconsistency, punctuation, register, spelling), style (awkward), terminology (inappropriate for context, inconsistent use), non-translation, other, or no-error.
Each error is classified as one of three categories: critical, major, and minor. Critical errors inhibit comprehension of the text. Major errors disrupt the flow, but what the text is trying to say is still understandable. Minor errors are technically errors, but do not disrupt the flow or hinder comprehension.
````

**assistant**

````text
Critical:
accuracy/addition - "of high-speed rail"
Major:
accuracy/mistranslation - "go to the reviews"
Minor:
style/awkward - "etc.,"

````

**user**

````text
English source:
```{SOURCE}```
Chinese translation:
```{TRANSLATION}```

Based on the source segment and machine translation surrounded with triple backticks, identify error types in the translation and classify them. The categories of errors are: accuracy (addition, mistranslation, omission, untranslated text), fluency (character encoding, grammar, inconsistency, punctuation, register, spelling), style (awkward), terminology (inappropriate for context, inconsistent use), non-translation, other, or no-error.
Each error is classified as one of three categories: critical, major, and minor. Critical errors inhibit comprehension of the text. Major errors disrupt the flow, but what the text is trying to say is still understandable. Minor errors are technically errors, but do not disrupt the flow or hinder comprehension.
````

### zhen（标签：Chinese → English）

**system**

````text
You are an annotator for the quality of machine translation. Your task is to identify errors and assess the quality of the translation.
````

**user**

````text
English source:
```I do apologise about this, we must gain permission from the account holder to discuss an order with another person, I apologise if this was done previously, however, I would not be able to discuss this with yourself without the account holders permission.```
German translation:
```Ich entschuldige mich dafür, wir müssen die Erlaubnis einholen, um eine Bestellung mit einer anderen Person zu besprechen. Ich entschuldige mich, falls dies zuvor geschehen wäre, aber ohne die Erlaubnis des Kontoinhabers wäre ich nicht in der Lage, dies mit dir involvement.```

Based on the source segment and machine translation surrounded with triple backticks, identify error types in the translation and classify them. The categories of errors are: accuracy (addition, mistranslation, omission, untranslated text), fluency (character encoding, grammar, inconsistency, punctuation, register, spelling), style (awkward), terminology (inappropriate for context, inconsistent use), non-translation, other, or no-error.
Each error is classified as one of three categories: critical, major, and minor. Critical errors inhibit comprehension of the text. Major errors disrupt the flow, but what the text is trying to say is still understandable. Minor errors are technically errors, but do not disrupt the flow or hinder comprehension.
````

**assistant**

````text
Critical:
no-error
Major:
accuracy/mistranslation - "involvement"
accuracy/omission - "the account holder"
Minor:
fluency/grammar - "wäre"
fluency/register - "dir"

````

**user**

````text
English source:
```Talks have resumed in Vienna to try to revive the nuclear pact, with both sides trying to gauge the prospects of success after the latest exchanges in the stop-start negotiations.```
Czech translation:
```Ve Vídni se ve Vídni obnovily rozhovory o oživení jaderného paktu, přičemž obě partaje se snaží posoudit vyhlídky na úspěch po posledních výměnách v jednáních.```

Based on the source segment and machine translation surrounded with triple backticks, identify error types in the translation and classify them. The categories of errors are: accuracy (addition, mistranslation, omission, untranslated text), fluency (character encoding, grammar, inconsistency, punctuation, register, spelling), style (awkward), terminology (inappropriate for context, inconsistent use), non-translation, other, or no-error.
Each error is classified as one of three categories: critical, major, and minor. Critical errors inhibit comprehension of the text. Major errors disrupt the flow, but what the text is trying to say is still understandable. Minor errors are technically errors, but do not disrupt the flow or hinder comprehension.
````

**assistant**

````text
Critical:
no-error
Major:
accuracy/addition - "ve Vídni"
accuracy/omission - "the stop-start"
Minor:
terminology/inappropriate for context - "partaje"

````

**user**

````text
Chinese source:
```大众点评乌鲁木齐家居卖场频道为您提供高铁居然之家地址，电话，营业时间等最新商户信息，找装修公司，就上大众点评```
English translation:
```Urumqi Home Furnishing Store Channel provides you with the latest business information such as the address, telephone number, business hours, etc., of high-speed rail, and find a decoration company, and go to the reviews.```

Based on the source segment and machine translation surrounded with triple backticks, identify error types in the translation and classify them. The categories of errors are: accuracy (addition, mistranslation, omission, untranslated text), fluency (character encoding, grammar, inconsistency, punctuation, register, spelling), style (awkward), terminology (inappropriate for context, inconsistent use), non-translation, other, or no-error.
Each error is classified as one of three categories: critical, major, and minor. Critical errors inhibit comprehension of the text. Major errors disrupt the flow, but what the text is trying to say is still understandable. Minor errors are technically errors, but do not disrupt the flow or hinder comprehension.
````

**assistant**

````text
Critical:
accuracy/addition - "of high-speed rail"
Major:
accuracy/mistranslation - "go to the reviews"
Minor:
style/awkward - "etc.,"

````

**user**

````text
Chinese source:
```{SOURCE}```
English translation:
```{TRANSLATION}```

Based on the source segment and machine translation surrounded with triple backticks, identify error types in the translation and classify them. The categories of errors are: accuracy (addition, mistranslation, omission, untranslated text), fluency (character encoding, grammar, inconsistency, punctuation, register, spelling), style (awkward), terminology (inappropriate for context, inconsistent use), non-translation, other, or no-error.
Each error is classified as one of three categories: critical, major, and minor. Critical errors inhibit comprehension of the text. Major errors disrupt the flow, but what the text is trying to say is still understandable. Minor errors are technically errors, but do not disrupt the flow or hinder comprehension.
````

## _json_repair

````json
{
  "system": "你是一个JSON格式修复助手。你的唯一任务是把输入的文本转换成合法的JSON对象，修复格式问题（例如多余文字、代码块围栏、未转义的引号、缺失引号、多余逗号等）。\nDo not re-evaluate the translation.\nDo not change any score values.\nDo not add or remove evaluation judgments.\nOnly repair JSON syntax, escaping, or schema formatting.",
  "user_template": "以下内容本应是一个合法的JSON对象，但格式有误。请只输出修复后的合法JSON对象，不要输出任何其他文字、不要使用代码块围栏：\n\n{BROKEN_RESPONSE}"
}
````

## ablate_D1

- kind: json；prompt_lang: zh；label_mode: direction

### enzh（标签：英语 → 中文）

**system**

````text
你是一名专业的机器翻译质量评估专家。评分范围为1到5分（5=优秀，1=很差）。 请依次从下列几个维度进行结构化评估，每个维度独立给出分数(1-5)和简要理由，最后给出一个综合整体分数。这些维度是互相配合的评估约束，而不是相互独立打分后简单平均，综合分数应反映你对译文的整体判断。
````

**user**

````text
源文（英语）：{SOURCE}
译文（中文）：{TRANSLATION}

【提示路由 Prompt Routing】按以下步骤组织你的评估过程：
1) 先标出源文中的关键术语，并说明其译法是否恰当；
2) 评估译文是否准确传达源文含义；
3) 按错误类型（误译、语义丢失等）分别给出反馈；
4) 检查段落结构是否清楚传达源文意思；
5) 分阶段给出反馈：先语法，再准确性，最后整体一致性。

【文化映射 Cultural Mapping】
1) 识别译文中涉及的文化习语或特定表达，并说明该译法的理由；
2) 判断译文是否考虑了目标文化的背景知识并做出恰当调整；
3) 评估跨文化适应情况，尤其在跨语言文化冲突处；
4) 检查译文是否符合目标文化的表达规范；
5) 分析目标文化背景对译文处理方式的影响，尤其在文化冲突或歧义之处。

【语境锚定 Contextual Grounding】
1) 判断译文是否适配任务背景，尤其是专业术语或领域知识；
2) 判断译文是否适配目标文化的语言风格（本地文化、历史或社会背景）；
3) 检查译文在处理复杂文化/语境要素时是否前后一致；
4) 判断是否提供了足够的背景信息帮助读者理解源文细节；
5) 判断译文是否满足目标语言在学术或专业领域的语境要求。

只输出一个 JSON 对象，不要有任何其他文字、不要用 markdown 代码块包裹，格式如下：
{
  "semantic_attribution": {"score": <1-5>, "rationale": "<一句话简述>"},
  "prompt_routing": {"score": <1-5>, "rationale": "<一句话简述>"},
  "cultural_mapping": {"score": <1-5>, "rationale": "<一句话简述>"},
  "contextual_grounding": {"score": <1-5>, "rationale": "<一句话简述>（若该维度未启用则省略此字段）"},
  "overall_score": <1-5，可以有一位小数>
}
````

### zhen（标签：中文 → 英语）

**system**

````text
你是一名专业的机器翻译质量评估专家。评分范围为1到5分（5=优秀，1=很差）。 请依次从下列几个维度进行结构化评估，每个维度独立给出分数(1-5)和简要理由，最后给出一个综合整体分数。这些维度是互相配合的评估约束，而不是相互独立打分后简单平均，综合分数应反映你对译文的整体判断。
````

**user**

````text
源文（中文）：{SOURCE}
译文（英语）：{TRANSLATION}

【提示路由 Prompt Routing】按以下步骤组织你的评估过程：
1) 先标出源文中的关键术语，并说明其译法是否恰当；
2) 评估译文是否准确传达源文含义；
3) 按错误类型（误译、语义丢失等）分别给出反馈；
4) 检查段落结构是否清楚传达源文意思；
5) 分阶段给出反馈：先语法，再准确性，最后整体一致性。

【文化映射 Cultural Mapping】
1) 识别译文中涉及的文化习语或特定表达，并说明该译法的理由；
2) 判断译文是否考虑了目标文化的背景知识并做出恰当调整；
3) 评估跨文化适应情况，尤其在跨语言文化冲突处；
4) 检查译文是否符合目标文化的表达规范；
5) 分析目标文化背景对译文处理方式的影响，尤其在文化冲突或歧义之处。

【语境锚定 Contextual Grounding】
1) 判断译文是否适配任务背景，尤其是专业术语或领域知识；
2) 判断译文是否适配目标文化的语言风格（本地文化、历史或社会背景）；
3) 检查译文在处理复杂文化/语境要素时是否前后一致；
4) 判断是否提供了足够的背景信息帮助读者理解源文细节；
5) 判断译文是否满足目标语言在学术或专业领域的语境要求。

只输出一个 JSON 对象，不要有任何其他文字、不要用 markdown 代码块包裹，格式如下：
{
  "semantic_attribution": {"score": <1-5>, "rationale": "<一句话简述>"},
  "prompt_routing": {"score": <1-5>, "rationale": "<一句话简述>"},
  "cultural_mapping": {"score": <1-5>, "rationale": "<一句话简述>"},
  "contextual_grounding": {"score": <1-5>, "rationale": "<一句话简述>（若该维度未启用则省略此字段）"},
  "overall_score": <1-5，可以有一位小数>
}
````

## ablate_D2

- kind: json；prompt_lang: zh；label_mode: direction

### enzh（标签：英语 → 中文）

**system**

````text
你是一名专业的机器翻译质量评估专家。评分范围为1到5分（5=优秀，1=很差）。 请依次从下列几个维度进行结构化评估，每个维度独立给出分数(1-5)和简要理由，最后给出一个综合整体分数。这些维度是互相配合的评估约束，而不是相互独立打分后简单平均，综合分数应反映你对译文的整体判断。
````

**user**

````text
源文（英语）：{SOURCE}
译文（中文）：{TRANSLATION}

【语义归因 Semantic Attribution】
1) 对照源文与译文，指出是否存在语义遗漏（信息丢失的具体成分）；
2) 找出误译或错误的词汇/短语；
3) 判断译文是否准确传达了源文的隐含意义，尤其涉及源语言文化背景时；
4) 检查一词多义的处理是否符合上下文；
5) 检查目标语言的语法结构是否造成语义歧义。

【文化映射 Cultural Mapping】
1) 识别译文中涉及的文化习语或特定表达，并说明该译法的理由；
2) 判断译文是否考虑了目标文化的背景知识并做出恰当调整；
3) 评估跨文化适应情况，尤其在跨语言文化冲突处；
4) 检查译文是否符合目标文化的表达规范；
5) 分析目标文化背景对译文处理方式的影响，尤其在文化冲突或歧义之处。

【语境锚定 Contextual Grounding】
1) 判断译文是否适配任务背景，尤其是专业术语或领域知识；
2) 判断译文是否适配目标文化的语言风格（本地文化、历史或社会背景）；
3) 检查译文在处理复杂文化/语境要素时是否前后一致；
4) 判断是否提供了足够的背景信息帮助读者理解源文细节；
5) 判断译文是否满足目标语言在学术或专业领域的语境要求。

只输出一个 JSON 对象，不要有任何其他文字、不要用 markdown 代码块包裹，格式如下：
{
  "semantic_attribution": {"score": <1-5>, "rationale": "<一句话简述>"},
  "prompt_routing": {"score": <1-5>, "rationale": "<一句话简述>"},
  "cultural_mapping": {"score": <1-5>, "rationale": "<一句话简述>"},
  "contextual_grounding": {"score": <1-5>, "rationale": "<一句话简述>（若该维度未启用则省略此字段）"},
  "overall_score": <1-5，可以有一位小数>
}
````

### zhen（标签：中文 → 英语）

**system**

````text
你是一名专业的机器翻译质量评估专家。评分范围为1到5分（5=优秀，1=很差）。 请依次从下列几个维度进行结构化评估，每个维度独立给出分数(1-5)和简要理由，最后给出一个综合整体分数。这些维度是互相配合的评估约束，而不是相互独立打分后简单平均，综合分数应反映你对译文的整体判断。
````

**user**

````text
源文（中文）：{SOURCE}
译文（英语）：{TRANSLATION}

【语义归因 Semantic Attribution】
1) 对照源文与译文，指出是否存在语义遗漏（信息丢失的具体成分）；
2) 找出误译或错误的词汇/短语；
3) 判断译文是否准确传达了源文的隐含意义，尤其涉及源语言文化背景时；
4) 检查一词多义的处理是否符合上下文；
5) 检查目标语言的语法结构是否造成语义歧义。

【文化映射 Cultural Mapping】
1) 识别译文中涉及的文化习语或特定表达，并说明该译法的理由；
2) 判断译文是否考虑了目标文化的背景知识并做出恰当调整；
3) 评估跨文化适应情况，尤其在跨语言文化冲突处；
4) 检查译文是否符合目标文化的表达规范；
5) 分析目标文化背景对译文处理方式的影响，尤其在文化冲突或歧义之处。

【语境锚定 Contextual Grounding】
1) 判断译文是否适配任务背景，尤其是专业术语或领域知识；
2) 判断译文是否适配目标文化的语言风格（本地文化、历史或社会背景）；
3) 检查译文在处理复杂文化/语境要素时是否前后一致；
4) 判断是否提供了足够的背景信息帮助读者理解源文细节；
5) 判断译文是否满足目标语言在学术或专业领域的语境要求。

只输出一个 JSON 对象，不要有任何其他文字、不要用 markdown 代码块包裹，格式如下：
{
  "semantic_attribution": {"score": <1-5>, "rationale": "<一句话简述>"},
  "prompt_routing": {"score": <1-5>, "rationale": "<一句话简述>"},
  "cultural_mapping": {"score": <1-5>, "rationale": "<一句话简述>"},
  "contextual_grounding": {"score": <1-5>, "rationale": "<一句话简述>（若该维度未启用则省略此字段）"},
  "overall_score": <1-5，可以有一位小数>
}
````

## ablate_D3

- kind: json；prompt_lang: zh；label_mode: direction

### enzh（标签：英语 → 中文）

**system**

````text
你是一名专业的机器翻译质量评估专家。评分范围为1到5分（5=优秀，1=很差）。 请依次从下列几个维度进行结构化评估，每个维度独立给出分数(1-5)和简要理由，最后给出一个综合整体分数。这些维度是互相配合的评估约束，而不是相互独立打分后简单平均，综合分数应反映你对译文的整体判断。
````

**user**

````text
源文（英语）：{SOURCE}
译文（中文）：{TRANSLATION}

【语义归因 Semantic Attribution】
1) 对照源文与译文，指出是否存在语义遗漏（信息丢失的具体成分）；
2) 找出误译或错误的词汇/短语；
3) 判断译文是否准确传达了源文的隐含意义，尤其涉及源语言文化背景时；
4) 检查一词多义的处理是否符合上下文；
5) 检查目标语言的语法结构是否造成语义歧义。

【提示路由 Prompt Routing】按以下步骤组织你的评估过程：
1) 先标出源文中的关键术语，并说明其译法是否恰当；
2) 评估译文是否准确传达源文含义；
3) 按错误类型（误译、语义丢失等）分别给出反馈；
4) 检查段落结构是否清楚传达源文意思；
5) 分阶段给出反馈：先语法，再准确性，最后整体一致性。

【语境锚定 Contextual Grounding】
1) 判断译文是否适配任务背景，尤其是专业术语或领域知识；
2) 判断译文是否适配目标文化的语言风格（本地文化、历史或社会背景）；
3) 检查译文在处理复杂文化/语境要素时是否前后一致；
4) 判断是否提供了足够的背景信息帮助读者理解源文细节；
5) 判断译文是否满足目标语言在学术或专业领域的语境要求。

只输出一个 JSON 对象，不要有任何其他文字、不要用 markdown 代码块包裹，格式如下：
{
  "semantic_attribution": {"score": <1-5>, "rationale": "<一句话简述>"},
  "prompt_routing": {"score": <1-5>, "rationale": "<一句话简述>"},
  "cultural_mapping": {"score": <1-5>, "rationale": "<一句话简述>"},
  "contextual_grounding": {"score": <1-5>, "rationale": "<一句话简述>（若该维度未启用则省略此字段）"},
  "overall_score": <1-5，可以有一位小数>
}
````

### zhen（标签：中文 → 英语）

**system**

````text
你是一名专业的机器翻译质量评估专家。评分范围为1到5分（5=优秀，1=很差）。 请依次从下列几个维度进行结构化评估，每个维度独立给出分数(1-5)和简要理由，最后给出一个综合整体分数。这些维度是互相配合的评估约束，而不是相互独立打分后简单平均，综合分数应反映你对译文的整体判断。
````

**user**

````text
源文（中文）：{SOURCE}
译文（英语）：{TRANSLATION}

【语义归因 Semantic Attribution】
1) 对照源文与译文，指出是否存在语义遗漏（信息丢失的具体成分）；
2) 找出误译或错误的词汇/短语；
3) 判断译文是否准确传达了源文的隐含意义，尤其涉及源语言文化背景时；
4) 检查一词多义的处理是否符合上下文；
5) 检查目标语言的语法结构是否造成语义歧义。

【提示路由 Prompt Routing】按以下步骤组织你的评估过程：
1) 先标出源文中的关键术语，并说明其译法是否恰当；
2) 评估译文是否准确传达源文含义；
3) 按错误类型（误译、语义丢失等）分别给出反馈；
4) 检查段落结构是否清楚传达源文意思；
5) 分阶段给出反馈：先语法，再准确性，最后整体一致性。

【语境锚定 Contextual Grounding】
1) 判断译文是否适配任务背景，尤其是专业术语或领域知识；
2) 判断译文是否适配目标文化的语言风格（本地文化、历史或社会背景）；
3) 检查译文在处理复杂文化/语境要素时是否前后一致；
4) 判断是否提供了足够的背景信息帮助读者理解源文细节；
5) 判断译文是否满足目标语言在学术或专业领域的语境要求。

只输出一个 JSON 对象，不要有任何其他文字、不要用 markdown 代码块包裹，格式如下：
{
  "semantic_attribution": {"score": <1-5>, "rationale": "<一句话简述>"},
  "prompt_routing": {"score": <1-5>, "rationale": "<一句话简述>"},
  "cultural_mapping": {"score": <1-5>, "rationale": "<一句话简述>"},
  "contextual_grounding": {"score": <1-5>, "rationale": "<一句话简述>（若该维度未启用则省略此字段）"},
  "overall_score": <1-5，可以有一位小数>
}
````

## ablate_D4

- kind: json；prompt_lang: zh；label_mode: direction

### enzh（标签：英语 → 中文）

**system**

````text
你是一名专业的机器翻译质量评估专家。评分范围为1到5分（5=优秀，1=很差）。 请依次从下列几个维度进行结构化评估，每个维度独立给出分数(1-5)和简要理由，最后给出一个综合整体分数。这些维度是互相配合的评估约束，而不是相互独立打分后简单平均，综合分数应反映你对译文的整体判断。
````

**user**

````text
源文（英语）：{SOURCE}
译文（中文）：{TRANSLATION}

【语义归因 Semantic Attribution】
1) 对照源文与译文，指出是否存在语义遗漏（信息丢失的具体成分）；
2) 找出误译或错误的词汇/短语；
3) 判断译文是否准确传达了源文的隐含意义，尤其涉及源语言文化背景时；
4) 检查一词多义的处理是否符合上下文；
5) 检查目标语言的语法结构是否造成语义歧义。

【提示路由 Prompt Routing】按以下步骤组织你的评估过程：
1) 先标出源文中的关键术语，并说明其译法是否恰当；
2) 评估译文是否准确传达源文含义；
3) 按错误类型（误译、语义丢失等）分别给出反馈；
4) 检查段落结构是否清楚传达源文意思；
5) 分阶段给出反馈：先语法，再准确性，最后整体一致性。

【文化映射 Cultural Mapping】
1) 识别译文中涉及的文化习语或特定表达，并说明该译法的理由；
2) 判断译文是否考虑了目标文化的背景知识并做出恰当调整；
3) 评估跨文化适应情况，尤其在跨语言文化冲突处；
4) 检查译文是否符合目标文化的表达规范；
5) 分析目标文化背景对译文处理方式的影响，尤其在文化冲突或歧义之处。

只输出一个 JSON 对象，不要有任何其他文字、不要用 markdown 代码块包裹，格式如下：
{
  "semantic_attribution": {"score": <1-5>, "rationale": "<一句话简述>"},
  "prompt_routing": {"score": <1-5>, "rationale": "<一句话简述>"},
  "cultural_mapping": {"score": <1-5>, "rationale": "<一句话简述>"},
  "contextual_grounding": {"score": <1-5>, "rationale": "<一句话简述>（若该维度未启用则省略此字段）"},
  "overall_score": <1-5，可以有一位小数>
}
````

### zhen（标签：中文 → 英语）

**system**

````text
你是一名专业的机器翻译质量评估专家。评分范围为1到5分（5=优秀，1=很差）。 请依次从下列几个维度进行结构化评估，每个维度独立给出分数(1-5)和简要理由，最后给出一个综合整体分数。这些维度是互相配合的评估约束，而不是相互独立打分后简单平均，综合分数应反映你对译文的整体判断。
````

**user**

````text
源文（中文）：{SOURCE}
译文（英语）：{TRANSLATION}

【语义归因 Semantic Attribution】
1) 对照源文与译文，指出是否存在语义遗漏（信息丢失的具体成分）；
2) 找出误译或错误的词汇/短语；
3) 判断译文是否准确传达了源文的隐含意义，尤其涉及源语言文化背景时；
4) 检查一词多义的处理是否符合上下文；
5) 检查目标语言的语法结构是否造成语义歧义。

【提示路由 Prompt Routing】按以下步骤组织你的评估过程：
1) 先标出源文中的关键术语，并说明其译法是否恰当；
2) 评估译文是否准确传达源文含义；
3) 按错误类型（误译、语义丢失等）分别给出反馈；
4) 检查段落结构是否清楚传达源文意思；
5) 分阶段给出反馈：先语法，再准确性，最后整体一致性。

【文化映射 Cultural Mapping】
1) 识别译文中涉及的文化习语或特定表达，并说明该译法的理由；
2) 判断译文是否考虑了目标文化的背景知识并做出恰当调整；
3) 评估跨文化适应情况，尤其在跨语言文化冲突处；
4) 检查译文是否符合目标文化的表达规范；
5) 分析目标文化背景对译文处理方式的影响，尤其在文化冲突或歧义之处。

只输出一个 JSON 对象，不要有任何其他文字、不要用 markdown 代码块包裹，格式如下：
{
  "semantic_attribution": {"score": <1-5>, "rationale": "<一句话简述>"},
  "prompt_routing": {"score": <1-5>, "rationale": "<一句话简述>"},
  "cultural_mapping": {"score": <1-5>, "rationale": "<一句话简述>"},
  "contextual_grounding": {"score": <1-5>, "rationale": "<一句话简述>（若该维度未启用则省略此字段）"},
  "overall_score": <1-5，可以有一位小数>
}
````

## baseline_flat

- kind: json；prompt_lang: zh；label_mode: direction

### enzh（标签：英语 → 中文）

**system**

````text
你是一名专业的机器翻译质量评估专家。评分范围为1到5分（5=优秀，1=很差）。 请只给出一个整体质量分数，不需要分维度、不需要理由。
````

**user**

````text
源文（英语）：{SOURCE}
译文（中文）：{TRANSLATION}

请给出该译文的整体质量评分。
只输出一个 JSON 对象，不要有任何其他文字，格式如下：
{"overall_score": <1到5的数字，可以有一位小数>}
````

### zhen（标签：中文 → 英语）

**system**

````text
你是一名专业的机器翻译质量评估专家。评分范围为1到5分（5=优秀，1=很差）。 请只给出一个整体质量分数，不需要分维度、不需要理由。
````

**user**

````text
源文（中文）：{SOURCE}
译文（英语）：{TRANSLATION}

请给出该译文的整体质量评分。
只输出一个 JSON 对象，不要有任何其他文字，格式如下：
{"overall_score": <1到5的数字，可以有一位小数>}
````

## baseline_flat_EN

- kind: json；prompt_lang: en；label_mode: direction

### enzh（标签：English → Chinese）

**system**

````text
You are a professional expert in machine translation quality evaluation. Scores range from 1 to 5 (5 = excellent, 1 = very poor). Please give only one overall quality score; no per-dimension scores and no rationale are needed.
````

**user**

````text
Source text (English): {SOURCE}
Translation (Chinese): {TRANSLATION}

Please give an overall quality score for this translation.
Output only one JSON object, with no other text, in the following format:
{"overall_score": <a number from 1 to 5, may have one decimal place>}
````

### zhen（标签：Chinese → English）

**system**

````text
You are a professional expert in machine translation quality evaluation. Scores range from 1 to 5 (5 = excellent, 1 = very poor). Please give only one overall quality score; no per-dimension scores and no rationale are needed.
````

**user**

````text
Source text (Chinese): {SOURCE}
Translation (English): {TRANSLATION}

Please give an overall quality score for this translation.
Output only one JSON object, with no other text, in the following format:
{"overall_score": <a number from 1 to 5, may have one decimal place>}
````

## baseline_flat_WRONGLABEL

- kind: json；prompt_lang: zh；label_mode: wrong_july

### enzh（标签：英语 → 中文）

**system**

````text
你是一名专业的机器翻译质量评估专家。评分范围为1到5分（5=优秀，1=很差）。 请只给出一个整体质量分数，不需要分维度、不需要理由。
````

**user**

````text
源文（英语）：{SOURCE}
译文（中文）：{TRANSLATION}

请给出该译文的整体质量评分。
只输出一个 JSON 对象，不要有任何其他文字，格式如下：
{"overall_score": <1到5的数字，可以有一位小数>}
````

### zhen（标签：英语 → 中文）

**system**

````text
你是一名专业的机器翻译质量评估专家。评分范围为1到5分（5=优秀，1=很差）。 请只给出一个整体质量分数，不需要分维度、不需要理由。
````

**user**

````text
源文（英语）：{SOURCE}
译文（中文）：{TRANSLATION}

请给出该译文的整体质量评分。
只输出一个 JSON 对象，不要有任何其他文字，格式如下：
{"overall_score": <1到5的数字，可以有一位小数>}
````

## filler_D1

- kind: json；prompt_lang: zh；label_mode: direction

### enzh（标签：英语 → 中文）

**system**

````text
你是一名专业的机器翻译质量评估专家。评分范围为1到5分（5=优秀，1=很差）。 请依次从下列几个维度进行结构化评估，每个维度独立给出分数(1-5)和简要理由，最后给出一个综合整体分数。这些维度是互相配合的评估约束，而不是相互独立打分后简单平均，综合分数应反映你对译文的整体判断。
````

**user**

````text
源文（英语）：{SOURCE}
译文（中文）：{TRANSLATION}

【语义归因 Semantic Attribution】
1) 请仔细通读源文全文；
2) 请仔细通读译文全文；
3) 请对照源文和译文进行整体比较，不要只看局部；
4) 请基于通读后的整体印象给出该方面的1-5分评分；
5) 请确保完整阅读全文各部分内容，不要跳过任何句子；
6) 请在给出分数前再次确认你的判断，并给出一句话简述。

【提示路由 Prompt Routing】按以下步骤组织你的评估过程：
1) 先标出源文中的关键术语，并说明其译法是否恰当；
2) 评估译文是否准确传达源文含义；
3) 按错误类型（误译、语义丢失等）分别给出反馈；
4) 检查段落结构是否清楚传达源文意思；
5) 分阶段给出反馈：先语法，再准确性，最后整体一致性。

【文化映射 Cultural Mapping】
1) 识别译文中涉及的文化习语或特定表达，并说明该译法的理由；
2) 判断译文是否考虑了目标文化的背景知识并做出恰当调整；
3) 评估跨文化适应情况，尤其在跨语言文化冲突处；
4) 检查译文是否符合目标文化的表达规范；
5) 分析目标文化背景对译文处理方式的影响，尤其在文化冲突或歧义之处。

【语境锚定 Contextual Grounding】
1) 判断译文是否适配任务背景，尤其是专业术语或领域知识；
2) 判断译文是否适配目标文化的语言风格（本地文化、历史或社会背景）；
3) 检查译文在处理复杂文化/语境要素时是否前后一致；
4) 判断是否提供了足够的背景信息帮助读者理解源文细节；
5) 判断译文是否满足目标语言在学术或专业领域的语境要求。

只输出一个 JSON 对象，不要有任何其他文字、不要用 markdown 代码块包裹，格式如下：
{
  "semantic_attribution": {"score": <1-5>, "rationale": "<一句话简述>"},
  "prompt_routing": {"score": <1-5>, "rationale": "<一句话简述>"},
  "cultural_mapping": {"score": <1-5>, "rationale": "<一句话简述>"},
  "contextual_grounding": {"score": <1-5>, "rationale": "<一句话简述>（若该维度未启用则省略此字段）"},
  "overall_score": <1-5，可以有一位小数>
}
````

### zhen（标签：中文 → 英语）

**system**

````text
你是一名专业的机器翻译质量评估专家。评分范围为1到5分（5=优秀，1=很差）。 请依次从下列几个维度进行结构化评估，每个维度独立给出分数(1-5)和简要理由，最后给出一个综合整体分数。这些维度是互相配合的评估约束，而不是相互独立打分后简单平均，综合分数应反映你对译文的整体判断。
````

**user**

````text
源文（中文）：{SOURCE}
译文（英语）：{TRANSLATION}

【语义归因 Semantic Attribution】
1) 请仔细通读源文全文；
2) 请仔细通读译文全文；
3) 请对照源文和译文进行整体比较，不要只看局部；
4) 请基于通读后的整体印象给出该方面的1-5分评分；
5) 请确保完整阅读全文各部分内容，不要跳过任何句子；
6) 请在给出分数前再次确认你的判断，并给出一句话简述。

【提示路由 Prompt Routing】按以下步骤组织你的评估过程：
1) 先标出源文中的关键术语，并说明其译法是否恰当；
2) 评估译文是否准确传达源文含义；
3) 按错误类型（误译、语义丢失等）分别给出反馈；
4) 检查段落结构是否清楚传达源文意思；
5) 分阶段给出反馈：先语法，再准确性，最后整体一致性。

【文化映射 Cultural Mapping】
1) 识别译文中涉及的文化习语或特定表达，并说明该译法的理由；
2) 判断译文是否考虑了目标文化的背景知识并做出恰当调整；
3) 评估跨文化适应情况，尤其在跨语言文化冲突处；
4) 检查译文是否符合目标文化的表达规范；
5) 分析目标文化背景对译文处理方式的影响，尤其在文化冲突或歧义之处。

【语境锚定 Contextual Grounding】
1) 判断译文是否适配任务背景，尤其是专业术语或领域知识；
2) 判断译文是否适配目标文化的语言风格（本地文化、历史或社会背景）；
3) 检查译文在处理复杂文化/语境要素时是否前后一致；
4) 判断是否提供了足够的背景信息帮助读者理解源文细节；
5) 判断译文是否满足目标语言在学术或专业领域的语境要求。

只输出一个 JSON 对象，不要有任何其他文字、不要用 markdown 代码块包裹，格式如下：
{
  "semantic_attribution": {"score": <1-5>, "rationale": "<一句话简述>"},
  "prompt_routing": {"score": <1-5>, "rationale": "<一句话简述>"},
  "cultural_mapping": {"score": <1-5>, "rationale": "<一句话简述>"},
  "contextual_grounding": {"score": <1-5>, "rationale": "<一句话简述>（若该维度未启用则省略此字段）"},
  "overall_score": <1-5，可以有一位小数>
}
````

## filler_D2

- kind: json；prompt_lang: zh；label_mode: direction

### enzh（标签：英语 → 中文）

**system**

````text
你是一名专业的机器翻译质量评估专家。评分范围为1到5分（5=优秀，1=很差）。 请依次从下列几个维度进行结构化评估，每个维度独立给出分数(1-5)和简要理由，最后给出一个综合整体分数。这些维度是互相配合的评估约束，而不是相互独立打分后简单平均，综合分数应反映你对译文的整体判断。
````

**user**

````text
源文（英语）：{SOURCE}
译文（中文）：{TRANSLATION}

【语义归因 Semantic Attribution】
1) 对照源文与译文，指出是否存在语义遗漏（信息丢失的具体成分）；
2) 找出误译或错误的词汇/短语；
3) 判断译文是否准确传达了源文的隐含意义，尤其涉及源语言文化背景时；
4) 检查一词多义的处理是否符合上下文；
5) 检查目标语言的语法结构是否造成语义歧义。

【提示路由 Prompt Routing】
1) 请仔细通读源文全文；
2) 请仔细通读译文全文；
3) 请对照源文和译文进行整体比较，不要只看局部；
4) 请基于通读后的整体印象给出该方面的1-5分评分；
5) 若源文或译文篇幅较长，请特别注意不要遗漏细节；
6) 请在给出分数前再次确认你的判断，并给出一句话简述。

【文化映射 Cultural Mapping】
1) 识别译文中涉及的文化习语或特定表达，并说明该译法的理由；
2) 判断译文是否考虑了目标文化的背景知识并做出恰当调整；
3) 评估跨文化适应情况，尤其在跨语言文化冲突处；
4) 检查译文是否符合目标文化的表达规范；
5) 分析目标文化背景对译文处理方式的影响，尤其在文化冲突或歧义之处。

【语境锚定 Contextual Grounding】
1) 判断译文是否适配任务背景，尤其是专业术语或领域知识；
2) 判断译文是否适配目标文化的语言风格（本地文化、历史或社会背景）；
3) 检查译文在处理复杂文化/语境要素时是否前后一致；
4) 判断是否提供了足够的背景信息帮助读者理解源文细节；
5) 判断译文是否满足目标语言在学术或专业领域的语境要求。

只输出一个 JSON 对象，不要有任何其他文字、不要用 markdown 代码块包裹，格式如下：
{
  "semantic_attribution": {"score": <1-5>, "rationale": "<一句话简述>"},
  "prompt_routing": {"score": <1-5>, "rationale": "<一句话简述>"},
  "cultural_mapping": {"score": <1-5>, "rationale": "<一句话简述>"},
  "contextual_grounding": {"score": <1-5>, "rationale": "<一句话简述>（若该维度未启用则省略此字段）"},
  "overall_score": <1-5，可以有一位小数>
}
````

### zhen（标签：中文 → 英语）

**system**

````text
你是一名专业的机器翻译质量评估专家。评分范围为1到5分（5=优秀，1=很差）。 请依次从下列几个维度进行结构化评估，每个维度独立给出分数(1-5)和简要理由，最后给出一个综合整体分数。这些维度是互相配合的评估约束，而不是相互独立打分后简单平均，综合分数应反映你对译文的整体判断。
````

**user**

````text
源文（中文）：{SOURCE}
译文（英语）：{TRANSLATION}

【语义归因 Semantic Attribution】
1) 对照源文与译文，指出是否存在语义遗漏（信息丢失的具体成分）；
2) 找出误译或错误的词汇/短语；
3) 判断译文是否准确传达了源文的隐含意义，尤其涉及源语言文化背景时；
4) 检查一词多义的处理是否符合上下文；
5) 检查目标语言的语法结构是否造成语义歧义。

【提示路由 Prompt Routing】
1) 请仔细通读源文全文；
2) 请仔细通读译文全文；
3) 请对照源文和译文进行整体比较，不要只看局部；
4) 请基于通读后的整体印象给出该方面的1-5分评分；
5) 若源文或译文篇幅较长，请特别注意不要遗漏细节；
6) 请在给出分数前再次确认你的判断，并给出一句话简述。

【文化映射 Cultural Mapping】
1) 识别译文中涉及的文化习语或特定表达，并说明该译法的理由；
2) 判断译文是否考虑了目标文化的背景知识并做出恰当调整；
3) 评估跨文化适应情况，尤其在跨语言文化冲突处；
4) 检查译文是否符合目标文化的表达规范；
5) 分析目标文化背景对译文处理方式的影响，尤其在文化冲突或歧义之处。

【语境锚定 Contextual Grounding】
1) 判断译文是否适配任务背景，尤其是专业术语或领域知识；
2) 判断译文是否适配目标文化的语言风格（本地文化、历史或社会背景）；
3) 检查译文在处理复杂文化/语境要素时是否前后一致；
4) 判断是否提供了足够的背景信息帮助读者理解源文细节；
5) 判断译文是否满足目标语言在学术或专业领域的语境要求。

只输出一个 JSON 对象，不要有任何其他文字、不要用 markdown 代码块包裹，格式如下：
{
  "semantic_attribution": {"score": <1-5>, "rationale": "<一句话简述>"},
  "prompt_routing": {"score": <1-5>, "rationale": "<一句话简述>"},
  "cultural_mapping": {"score": <1-5>, "rationale": "<一句话简述>"},
  "contextual_grounding": {"score": <1-5>, "rationale": "<一句话简述>（若该维度未启用则省略此字段）"},
  "overall_score": <1-5，可以有一位小数>
}
````

## filler_D3

- kind: json；prompt_lang: zh；label_mode: direction

### enzh（标签：英语 → 中文）

**system**

````text
你是一名专业的机器翻译质量评估专家。评分范围为1到5分（5=优秀，1=很差）。 请依次从下列几个维度进行结构化评估，每个维度独立给出分数(1-5)和简要理由，最后给出一个综合整体分数。这些维度是互相配合的评估约束，而不是相互独立打分后简单平均，综合分数应反映你对译文的整体判断。
````

**user**

````text
源文（英语）：{SOURCE}
译文（中文）：{TRANSLATION}

【语义归因 Semantic Attribution】
1) 对照源文与译文，指出是否存在语义遗漏（信息丢失的具体成分）；
2) 找出误译或错误的词汇/短语；
3) 判断译文是否准确传达了源文的隐含意义，尤其涉及源语言文化背景时；
4) 检查一词多义的处理是否符合上下文；
5) 检查目标语言的语法结构是否造成语义歧义。

【提示路由 Prompt Routing】按以下步骤组织你的评估过程：
1) 先标出源文中的关键术语，并说明其译法是否恰当；
2) 评估译文是否准确传达源文含义；
3) 按错误类型（误译、语义丢失等）分别给出反馈；
4) 检查段落结构是否清楚传达源文意思；
5) 分阶段给出反馈：先语法，再准确性，最后整体一致性。

【文化映射 Cultural Mapping】
1) 请仔细通读源文全文；
2) 请仔细通读译文全文；
3) 请对照源文和译文进行整体比较，不要只看局部；
4) 请基于通读后的整体印象给出该方面的1-5分评分；
5) 若源文或译文篇幅较长，请特别注意不要遗漏细节；
6) 请在给出分数前再次确认你的判断，并给出一句话简述。

【语境锚定 Contextual Grounding】
1) 判断译文是否适配任务背景，尤其是专业术语或领域知识；
2) 判断译文是否适配目标文化的语言风格（本地文化、历史或社会背景）；
3) 检查译文在处理复杂文化/语境要素时是否前后一致；
4) 判断是否提供了足够的背景信息帮助读者理解源文细节；
5) 判断译文是否满足目标语言在学术或专业领域的语境要求。

只输出一个 JSON 对象，不要有任何其他文字、不要用 markdown 代码块包裹，格式如下：
{
  "semantic_attribution": {"score": <1-5>, "rationale": "<一句话简述>"},
  "prompt_routing": {"score": <1-5>, "rationale": "<一句话简述>"},
  "cultural_mapping": {"score": <1-5>, "rationale": "<一句话简述>"},
  "contextual_grounding": {"score": <1-5>, "rationale": "<一句话简述>（若该维度未启用则省略此字段）"},
  "overall_score": <1-5，可以有一位小数>
}
````

### zhen（标签：中文 → 英语）

**system**

````text
你是一名专业的机器翻译质量评估专家。评分范围为1到5分（5=优秀，1=很差）。 请依次从下列几个维度进行结构化评估，每个维度独立给出分数(1-5)和简要理由，最后给出一个综合整体分数。这些维度是互相配合的评估约束，而不是相互独立打分后简单平均，综合分数应反映你对译文的整体判断。
````

**user**

````text
源文（中文）：{SOURCE}
译文（英语）：{TRANSLATION}

【语义归因 Semantic Attribution】
1) 对照源文与译文，指出是否存在语义遗漏（信息丢失的具体成分）；
2) 找出误译或错误的词汇/短语；
3) 判断译文是否准确传达了源文的隐含意义，尤其涉及源语言文化背景时；
4) 检查一词多义的处理是否符合上下文；
5) 检查目标语言的语法结构是否造成语义歧义。

【提示路由 Prompt Routing】按以下步骤组织你的评估过程：
1) 先标出源文中的关键术语，并说明其译法是否恰当；
2) 评估译文是否准确传达源文含义；
3) 按错误类型（误译、语义丢失等）分别给出反馈；
4) 检查段落结构是否清楚传达源文意思；
5) 分阶段给出反馈：先语法，再准确性，最后整体一致性。

【文化映射 Cultural Mapping】
1) 请仔细通读源文全文；
2) 请仔细通读译文全文；
3) 请对照源文和译文进行整体比较，不要只看局部；
4) 请基于通读后的整体印象给出该方面的1-5分评分；
5) 若源文或译文篇幅较长，请特别注意不要遗漏细节；
6) 请在给出分数前再次确认你的判断，并给出一句话简述。

【语境锚定 Contextual Grounding】
1) 判断译文是否适配任务背景，尤其是专业术语或领域知识；
2) 判断译文是否适配目标文化的语言风格（本地文化、历史或社会背景）；
3) 检查译文在处理复杂文化/语境要素时是否前后一致；
4) 判断是否提供了足够的背景信息帮助读者理解源文细节；
5) 判断译文是否满足目标语言在学术或专业领域的语境要求。

只输出一个 JSON 对象，不要有任何其他文字、不要用 markdown 代码块包裹，格式如下：
{
  "semantic_attribution": {"score": <1-5>, "rationale": "<一句话简述>"},
  "prompt_routing": {"score": <1-5>, "rationale": "<一句话简述>"},
  "cultural_mapping": {"score": <1-5>, "rationale": "<一句话简述>"},
  "contextual_grounding": {"score": <1-5>, "rationale": "<一句话简述>（若该维度未启用则省略此字段）"},
  "overall_score": <1-5，可以有一位小数>
}
````

## filler_D4

- kind: json；prompt_lang: zh；label_mode: direction

### enzh（标签：英语 → 中文）

**system**

````text
你是一名专业的机器翻译质量评估专家。评分范围为1到5分（5=优秀，1=很差）。 请依次从下列几个维度进行结构化评估，每个维度独立给出分数(1-5)和简要理由，最后给出一个综合整体分数。这些维度是互相配合的评估约束，而不是相互独立打分后简单平均，综合分数应反映你对译文的整体判断。
````

**user**

````text
源文（英语）：{SOURCE}
译文（中文）：{TRANSLATION}

【语义归因 Semantic Attribution】
1) 对照源文与译文，指出是否存在语义遗漏（信息丢失的具体成分）；
2) 找出误译或错误的词汇/短语；
3) 判断译文是否准确传达了源文的隐含意义，尤其涉及源语言文化背景时；
4) 检查一词多义的处理是否符合上下文；
5) 检查目标语言的语法结构是否造成语义歧义。

【提示路由 Prompt Routing】按以下步骤组织你的评估过程：
1) 先标出源文中的关键术语，并说明其译法是否恰当；
2) 评估译文是否准确传达源文含义；
3) 按错误类型（误译、语义丢失等）分别给出反馈；
4) 检查段落结构是否清楚传达源文意思；
5) 分阶段给出反馈：先语法，再准确性，最后整体一致性。

【文化映射 Cultural Mapping】
1) 识别译文中涉及的文化习语或特定表达，并说明该译法的理由；
2) 判断译文是否考虑了目标文化的背景知识并做出恰当调整；
3) 评估跨文化适应情况，尤其在跨语言文化冲突处；
4) 检查译文是否符合目标文化的表达规范；
5) 分析目标文化背景对译文处理方式的影响，尤其在文化冲突或歧义之处。

【语境锚定 Contextual Grounding】
1) 请仔细通读源文全文；
2) 请仔细通读译文全文；
3) 请对照源文和译文进行整体比较，不要只看局部；
4) 请基于通读后的整体印象给出该方面的1-5分评分；
5) 若源文或译文篇幅较长，请特别注意不要遗漏细节；
6) 请在给出分数前再次确认你的判断，并给出一句话简述。

只输出一个 JSON 对象，不要有任何其他文字、不要用 markdown 代码块包裹，格式如下：
{
  "semantic_attribution": {"score": <1-5>, "rationale": "<一句话简述>"},
  "prompt_routing": {"score": <1-5>, "rationale": "<一句话简述>"},
  "cultural_mapping": {"score": <1-5>, "rationale": "<一句话简述>"},
  "contextual_grounding": {"score": <1-5>, "rationale": "<一句话简述>（若该维度未启用则省略此字段）"},
  "overall_score": <1-5，可以有一位小数>
}
````

### zhen（标签：中文 → 英语）

**system**

````text
你是一名专业的机器翻译质量评估专家。评分范围为1到5分（5=优秀，1=很差）。 请依次从下列几个维度进行结构化评估，每个维度独立给出分数(1-5)和简要理由，最后给出一个综合整体分数。这些维度是互相配合的评估约束，而不是相互独立打分后简单平均，综合分数应反映你对译文的整体判断。
````

**user**

````text
源文（中文）：{SOURCE}
译文（英语）：{TRANSLATION}

【语义归因 Semantic Attribution】
1) 对照源文与译文，指出是否存在语义遗漏（信息丢失的具体成分）；
2) 找出误译或错误的词汇/短语；
3) 判断译文是否准确传达了源文的隐含意义，尤其涉及源语言文化背景时；
4) 检查一词多义的处理是否符合上下文；
5) 检查目标语言的语法结构是否造成语义歧义。

【提示路由 Prompt Routing】按以下步骤组织你的评估过程：
1) 先标出源文中的关键术语，并说明其译法是否恰当；
2) 评估译文是否准确传达源文含义；
3) 按错误类型（误译、语义丢失等）分别给出反馈；
4) 检查段落结构是否清楚传达源文意思；
5) 分阶段给出反馈：先语法，再准确性，最后整体一致性。

【文化映射 Cultural Mapping】
1) 识别译文中涉及的文化习语或特定表达，并说明该译法的理由；
2) 判断译文是否考虑了目标文化的背景知识并做出恰当调整；
3) 评估跨文化适应情况，尤其在跨语言文化冲突处；
4) 检查译文是否符合目标文化的表达规范；
5) 分析目标文化背景对译文处理方式的影响，尤其在文化冲突或歧义之处。

【语境锚定 Contextual Grounding】
1) 请仔细通读源文全文；
2) 请仔细通读译文全文；
3) 请对照源文和译文进行整体比较，不要只看局部；
4) 请基于通读后的整体印象给出该方面的1-5分评分；
5) 若源文或译文篇幅较长，请特别注意不要遗漏细节；
6) 请在给出分数前再次确认你的判断，并给出一句话简述。

只输出一个 JSON 对象，不要有任何其他文字、不要用 markdown 代码块包裹，格式如下：
{
  "semantic_attribution": {"score": <1-5>, "rationale": "<一句话简述>"},
  "prompt_routing": {"score": <1-5>, "rationale": "<一句话简述>"},
  "cultural_mapping": {"score": <1-5>, "rationale": "<一句话简述>"},
  "contextual_grounding": {"score": <1-5>, "rationale": "<一句话简述>（若该维度未启用则省略此字段）"},
  "overall_score": <1-5，可以有一位小数>
}
````

## four_d_full

- kind: json；prompt_lang: zh；label_mode: direction

### enzh（标签：英语 → 中文）

**system**

````text
你是一名专业的机器翻译质量评估专家。评分范围为1到5分（5=优秀，1=很差）。 请依次从下列几个维度进行结构化评估，每个维度独立给出分数(1-5)和简要理由，最后给出一个综合整体分数。这些维度是互相配合的评估约束，而不是相互独立打分后简单平均，综合分数应反映你对译文的整体判断。
````

**user**

````text
源文（英语）：{SOURCE}
译文（中文）：{TRANSLATION}

【语义归因 Semantic Attribution】
1) 对照源文与译文，指出是否存在语义遗漏（信息丢失的具体成分）；
2) 找出误译或错误的词汇/短语；
3) 判断译文是否准确传达了源文的隐含意义，尤其涉及源语言文化背景时；
4) 检查一词多义的处理是否符合上下文；
5) 检查目标语言的语法结构是否造成语义歧义。

【提示路由 Prompt Routing】按以下步骤组织你的评估过程：
1) 先标出源文中的关键术语，并说明其译法是否恰当；
2) 评估译文是否准确传达源文含义；
3) 按错误类型（误译、语义丢失等）分别给出反馈；
4) 检查段落结构是否清楚传达源文意思；
5) 分阶段给出反馈：先语法，再准确性，最后整体一致性。

【文化映射 Cultural Mapping】
1) 识别译文中涉及的文化习语或特定表达，并说明该译法的理由；
2) 判断译文是否考虑了目标文化的背景知识并做出恰当调整；
3) 评估跨文化适应情况，尤其在跨语言文化冲突处；
4) 检查译文是否符合目标文化的表达规范；
5) 分析目标文化背景对译文处理方式的影响，尤其在文化冲突或歧义之处。

【语境锚定 Contextual Grounding】
1) 判断译文是否适配任务背景，尤其是专业术语或领域知识；
2) 判断译文是否适配目标文化的语言风格（本地文化、历史或社会背景）；
3) 检查译文在处理复杂文化/语境要素时是否前后一致；
4) 判断是否提供了足够的背景信息帮助读者理解源文细节；
5) 判断译文是否满足目标语言在学术或专业领域的语境要求。

只输出一个 JSON 对象，不要有任何其他文字、不要用 markdown 代码块包裹，格式如下：
{
  "semantic_attribution": {"score": <1-5>, "rationale": "<一句话简述>"},
  "prompt_routing": {"score": <1-5>, "rationale": "<一句话简述>"},
  "cultural_mapping": {"score": <1-5>, "rationale": "<一句话简述>"},
  "contextual_grounding": {"score": <1-5>, "rationale": "<一句话简述>（若该维度未启用则省略此字段）"},
  "overall_score": <1-5，可以有一位小数>
}
````

### zhen（标签：中文 → 英语）

**system**

````text
你是一名专业的机器翻译质量评估专家。评分范围为1到5分（5=优秀，1=很差）。 请依次从下列几个维度进行结构化评估，每个维度独立给出分数(1-5)和简要理由，最后给出一个综合整体分数。这些维度是互相配合的评估约束，而不是相互独立打分后简单平均，综合分数应反映你对译文的整体判断。
````

**user**

````text
源文（中文）：{SOURCE}
译文（英语）：{TRANSLATION}

【语义归因 Semantic Attribution】
1) 对照源文与译文，指出是否存在语义遗漏（信息丢失的具体成分）；
2) 找出误译或错误的词汇/短语；
3) 判断译文是否准确传达了源文的隐含意义，尤其涉及源语言文化背景时；
4) 检查一词多义的处理是否符合上下文；
5) 检查目标语言的语法结构是否造成语义歧义。

【提示路由 Prompt Routing】按以下步骤组织你的评估过程：
1) 先标出源文中的关键术语，并说明其译法是否恰当；
2) 评估译文是否准确传达源文含义；
3) 按错误类型（误译、语义丢失等）分别给出反馈；
4) 检查段落结构是否清楚传达源文意思；
5) 分阶段给出反馈：先语法，再准确性，最后整体一致性。

【文化映射 Cultural Mapping】
1) 识别译文中涉及的文化习语或特定表达，并说明该译法的理由；
2) 判断译文是否考虑了目标文化的背景知识并做出恰当调整；
3) 评估跨文化适应情况，尤其在跨语言文化冲突处；
4) 检查译文是否符合目标文化的表达规范；
5) 分析目标文化背景对译文处理方式的影响，尤其在文化冲突或歧义之处。

【语境锚定 Contextual Grounding】
1) 判断译文是否适配任务背景，尤其是专业术语或领域知识；
2) 判断译文是否适配目标文化的语言风格（本地文化、历史或社会背景）；
3) 检查译文在处理复杂文化/语境要素时是否前后一致；
4) 判断是否提供了足够的背景信息帮助读者理解源文细节；
5) 判断译文是否满足目标语言在学术或专业领域的语境要求。

只输出一个 JSON 对象，不要有任何其他文字、不要用 markdown 代码块包裹，格式如下：
{
  "semantic_attribution": {"score": <1-5>, "rationale": "<一句话简述>"},
  "prompt_routing": {"score": <1-5>, "rationale": "<一句话简述>"},
  "cultural_mapping": {"score": <1-5>, "rationale": "<一句话简述>"},
  "contextual_grounding": {"score": <1-5>, "rationale": "<一句话简述>（若该维度未启用则省略此字段）"},
  "overall_score": <1-5，可以有一位小数>
}
````

## four_d_full_EN

- kind: json；prompt_lang: en；label_mode: direction

### enzh（标签：English → Chinese）

**system**

````text
You are a professional expert in machine translation quality evaluation. Scores range from 1 to 5 (5 = excellent, 1 = very poor). Please carry out a structured evaluation along each of the following dimensions in turn, giving each dimension its own score (1-5) and a brief rationale, and finally give one combined overall score. These dimensions are mutually coordinated evaluation constraints, not independent scores to be simply averaged; the combined score should reflect your overall judgement of the translation.
````

**user**

````text
Source text (English): {SOURCE}
Translation (Chinese): {TRANSLATION}

[Semantic Attribution]
1) Compare the source text with the translation and point out whether there are semantic omissions (the specific elements of information that are lost);
2) Identify mistranslated or incorrect words/phrases;
3) Judge whether the translation accurately conveys the implied meaning of the source text, especially where the cultural background of the source language is involved;
4) Check whether polysemous words are handled in a way that fits the context;
5) Check whether the grammatical structure of the target language causes semantic ambiguity.

[Prompt Routing] Organize your evaluation process according to the following steps:
1) First mark the key terms in the source text and state whether their translations are appropriate;
2) Evaluate whether the translation accurately conveys the meaning of the source text;
3) Give feedback separately by error type (mistranslation, loss of meaning, etc.);
4) Check whether the paragraph structure clearly conveys the meaning of the source text;
5) Give feedback in stages: grammar first, then accuracy, and finally overall consistency.

[Cultural Mapping]
1) Identify the cultural idioms or specific expressions involved in the translation, and explain the reasoning behind that rendering;
2) Judge whether the translation takes the background knowledge of the target culture into account and makes appropriate adjustments;
3) Evaluate the cross-cultural adaptation, especially where there are cross-linguistic cultural conflicts;
4) Check whether the translation conforms to the expressive norms of the target culture;
5) Analyse how the target-culture background affects the way the translation is handled, especially where there is cultural conflict or ambiguity.

[Contextual Grounding]
1) Judge whether the translation suits the task background, especially specialized terminology or domain knowledge;
2) Judge whether the translation suits the linguistic style of the target culture (local culture, historical or social background);
3) Check whether the translation is consistent in its handling of complex cultural/contextual elements;
4) Judge whether enough background information is provided to help readers understand the details of the source text;
5) Judge whether the translation meets the contextual requirements of the target language in academic or professional fields.

Output only one JSON object, with no other text and without wrapping it in a markdown code block, in the following format:
{
  "semantic_attribution": {"score": <1-5>, "rationale": "<one-sentence summary>"},
  "prompt_routing": {"score": <1-5>, "rationale": "<one-sentence summary>"},
  "cultural_mapping": {"score": <1-5>, "rationale": "<one-sentence summary>"},
  "contextual_grounding": {"score": <1-5>, "rationale": "<one-sentence summary> (omit this field if this dimension is not enabled)"},
  "overall_score": <1-5, may have one decimal place>
}
````

### zhen（标签：Chinese → English）

**system**

````text
You are a professional expert in machine translation quality evaluation. Scores range from 1 to 5 (5 = excellent, 1 = very poor). Please carry out a structured evaluation along each of the following dimensions in turn, giving each dimension its own score (1-5) and a brief rationale, and finally give one combined overall score. These dimensions are mutually coordinated evaluation constraints, not independent scores to be simply averaged; the combined score should reflect your overall judgement of the translation.
````

**user**

````text
Source text (Chinese): {SOURCE}
Translation (English): {TRANSLATION}

[Semantic Attribution]
1) Compare the source text with the translation and point out whether there are semantic omissions (the specific elements of information that are lost);
2) Identify mistranslated or incorrect words/phrases;
3) Judge whether the translation accurately conveys the implied meaning of the source text, especially where the cultural background of the source language is involved;
4) Check whether polysemous words are handled in a way that fits the context;
5) Check whether the grammatical structure of the target language causes semantic ambiguity.

[Prompt Routing] Organize your evaluation process according to the following steps:
1) First mark the key terms in the source text and state whether their translations are appropriate;
2) Evaluate whether the translation accurately conveys the meaning of the source text;
3) Give feedback separately by error type (mistranslation, loss of meaning, etc.);
4) Check whether the paragraph structure clearly conveys the meaning of the source text;
5) Give feedback in stages: grammar first, then accuracy, and finally overall consistency.

[Cultural Mapping]
1) Identify the cultural idioms or specific expressions involved in the translation, and explain the reasoning behind that rendering;
2) Judge whether the translation takes the background knowledge of the target culture into account and makes appropriate adjustments;
3) Evaluate the cross-cultural adaptation, especially where there are cross-linguistic cultural conflicts;
4) Check whether the translation conforms to the expressive norms of the target culture;
5) Analyse how the target-culture background affects the way the translation is handled, especially where there is cultural conflict or ambiguity.

[Contextual Grounding]
1) Judge whether the translation suits the task background, especially specialized terminology or domain knowledge;
2) Judge whether the translation suits the linguistic style of the target culture (local culture, historical or social background);
3) Check whether the translation is consistent in its handling of complex cultural/contextual elements;
4) Judge whether enough background information is provided to help readers understand the details of the source text;
5) Judge whether the translation meets the contextual requirements of the target language in academic or professional fields.

Output only one JSON object, with no other text and without wrapping it in a markdown code block, in the following format:
{
  "semantic_attribution": {"score": <1-5>, "rationale": "<one-sentence summary>"},
  "prompt_routing": {"score": <1-5>, "rationale": "<one-sentence summary>"},
  "cultural_mapping": {"score": <1-5>, "rationale": "<one-sentence summary>"},
  "contextual_grounding": {"score": <1-5>, "rationale": "<one-sentence summary> (omit this field if this dimension is not enabled)"},
  "overall_score": <1-5, may have one decimal place>
}
````

## four_d_full_WRONGLABEL

- kind: json；prompt_lang: zh；label_mode: wrong_july

### enzh（标签：英语 → 中文）

**system**

````text
你是一名专业的机器翻译质量评估专家。评分范围为1到5分（5=优秀，1=很差）。 请依次从下列几个维度进行结构化评估，每个维度独立给出分数(1-5)和简要理由，最后给出一个综合整体分数。这些维度是互相配合的评估约束，而不是相互独立打分后简单平均，综合分数应反映你对译文的整体判断。
````

**user**

````text
源文（英语）：{SOURCE}
译文（中文）：{TRANSLATION}

【语义归因 Semantic Attribution】
1) 对照源文与译文，指出是否存在语义遗漏（信息丢失的具体成分）；
2) 找出误译或错误的词汇/短语；
3) 判断译文是否准确传达了源文的隐含意义，尤其涉及源语言文化背景时；
4) 检查一词多义的处理是否符合上下文；
5) 检查目标语言的语法结构是否造成语义歧义。

【提示路由 Prompt Routing】按以下步骤组织你的评估过程：
1) 先标出源文中的关键术语，并说明其译法是否恰当；
2) 评估译文是否准确传达源文含义；
3) 按错误类型（误译、语义丢失等）分别给出反馈；
4) 检查段落结构是否清楚传达源文意思；
5) 分阶段给出反馈：先语法，再准确性，最后整体一致性。

【文化映射 Cultural Mapping】
1) 识别译文中涉及的文化习语或特定表达，并说明该译法的理由；
2) 判断译文是否考虑了目标文化的背景知识并做出恰当调整；
3) 评估跨文化适应情况，尤其在跨语言文化冲突处；
4) 检查译文是否符合目标文化的表达规范；
5) 分析目标文化背景对译文处理方式的影响，尤其在文化冲突或歧义之处。

【语境锚定 Contextual Grounding】
1) 判断译文是否适配任务背景，尤其是专业术语或领域知识；
2) 判断译文是否适配目标文化的语言风格（本地文化、历史或社会背景）；
3) 检查译文在处理复杂文化/语境要素时是否前后一致；
4) 判断是否提供了足够的背景信息帮助读者理解源文细节；
5) 判断译文是否满足目标语言在学术或专业领域的语境要求。

只输出一个 JSON 对象，不要有任何其他文字、不要用 markdown 代码块包裹，格式如下：
{
  "semantic_attribution": {"score": <1-5>, "rationale": "<一句话简述>"},
  "prompt_routing": {"score": <1-5>, "rationale": "<一句话简述>"},
  "cultural_mapping": {"score": <1-5>, "rationale": "<一句话简述>"},
  "contextual_grounding": {"score": <1-5>, "rationale": "<一句话简述>（若该维度未启用则省略此字段）"},
  "overall_score": <1-5，可以有一位小数>
}
````

### zhen（标签：英语 → 中文）

**system**

````text
你是一名专业的机器翻译质量评估专家。评分范围为1到5分（5=优秀，1=很差）。 请依次从下列几个维度进行结构化评估，每个维度独立给出分数(1-5)和简要理由，最后给出一个综合整体分数。这些维度是互相配合的评估约束，而不是相互独立打分后简单平均，综合分数应反映你对译文的整体判断。
````

**user**

````text
源文（英语）：{SOURCE}
译文（中文）：{TRANSLATION}

【语义归因 Semantic Attribution】
1) 对照源文与译文，指出是否存在语义遗漏（信息丢失的具体成分）；
2) 找出误译或错误的词汇/短语；
3) 判断译文是否准确传达了源文的隐含意义，尤其涉及源语言文化背景时；
4) 检查一词多义的处理是否符合上下文；
5) 检查目标语言的语法结构是否造成语义歧义。

【提示路由 Prompt Routing】按以下步骤组织你的评估过程：
1) 先标出源文中的关键术语，并说明其译法是否恰当；
2) 评估译文是否准确传达源文含义；
3) 按错误类型（误译、语义丢失等）分别给出反馈；
4) 检查段落结构是否清楚传达源文意思；
5) 分阶段给出反馈：先语法，再准确性，最后整体一致性。

【文化映射 Cultural Mapping】
1) 识别译文中涉及的文化习语或特定表达，并说明该译法的理由；
2) 判断译文是否考虑了目标文化的背景知识并做出恰当调整；
3) 评估跨文化适应情况，尤其在跨语言文化冲突处；
4) 检查译文是否符合目标文化的表达规范；
5) 分析目标文化背景对译文处理方式的影响，尤其在文化冲突或歧义之处。

【语境锚定 Contextual Grounding】
1) 判断译文是否适配任务背景，尤其是专业术语或领域知识；
2) 判断译文是否适配目标文化的语言风格（本地文化、历史或社会背景）；
3) 检查译文在处理复杂文化/语境要素时是否前后一致；
4) 判断是否提供了足够的背景信息帮助读者理解源文细节；
5) 判断译文是否满足目标语言在学术或专业领域的语境要求。

只输出一个 JSON 对象，不要有任何其他文字、不要用 markdown 代码块包裹，格式如下：
{
  "semantic_attribution": {"score": <1-5>, "rationale": "<一句话简述>"},
  "prompt_routing": {"score": <1-5>, "rationale": "<一句话简述>"},
  "cultural_mapping": {"score": <1-5>, "rationale": "<一句话简述>"},
  "contextual_grounding": {"score": <1-5>, "rationale": "<一句话简述>（若该维度未启用则省略此字段）"},
  "overall_score": <1-5，可以有一位小数>
}
````

## matched_length_flat

- kind: json；prompt_lang: zh；label_mode: direction

### enzh（标签：英语 → 中文）

**system**

````text
你是一名专业的机器翻译质量评估专家。评分范围为1到5分（5=优秀，1=很差）。 请按下列JSON结构给出四个方面的分项评分和一个整体评分，每个方面独立给出分数(1-5)和简要说明。
````

**user**

````text
源文（英语）：{SOURCE}
译文（中文）：{TRANSLATION}

【语义归因 Semantic Attribution】
1) 请仔细通读源文全文；
2) 请仔细通读译文全文；
3) 请对照源文和译文进行整体比较，不要只看局部；
4) 请基于通读后的整体印象给出该方面的1-5分评分；
5) 若源文或译文篇幅较长，请特别注意不要遗漏细节；
6) 请在给出分数前再次确认你的判断，并给出一句话简述。

【提示路由 Prompt Routing】
1) 请仔细通读源文全文；
2) 请仔细通读译文全文；
3) 请对照源文和译文进行整体比较，不要只看局部；
4) 请基于通读后的整体印象给出该方面的1-5分评分；
5) 若源文或译文篇幅较长，请特别注意不要遗漏细节；
6) 请在给出分数前再次确认你的判断，并给出一句话简述。

【文化映射 Cultural Mapping】
1) 请仔细通读源文全文；
2) 请仔细通读译文全文；
3) 请对照源文和译文进行整体比较，不要只看局部；
4) 请基于通读后的整体印象给出该方面的1-5分评分；
5) 若源文或译文篇幅较长，请特别注意不要遗漏细节；
6) 请在给出分数前再次确认你的判断，并给出一句话简述。

【语境锚定 Contextual Grounding】
1) 请仔细通读源文全文；
2) 请仔细通读译文全文；
3) 请对照源文和译文进行整体比较，不要只看局部；
4) 请基于通读后的整体印象给出该方面的1-5分评分；
5) 若源文或译文篇幅较长，请特别注意不要遗漏细节；
6) 请在给出分数前再次确认你的判断，并给出一句话简述。

只输出一个 JSON 对象，不要有任何其他文字、不要用 markdown 代码块包裹，格式如下：
{
  "semantic_attribution": {"score": <1-5>, "rationale": "<一句话简述>"},
  "prompt_routing": {"score": <1-5>, "rationale": "<一句话简述>"},
  "cultural_mapping": {"score": <1-5>, "rationale": "<一句话简述>"},
  "contextual_grounding": {"score": <1-5>, "rationale": "<一句话简述>（若该维度未启用则省略此字段）"},
  "overall_score": <1-5，可以有一位小数>
}
````

### zhen（标签：中文 → 英语）

**system**

````text
你是一名专业的机器翻译质量评估专家。评分范围为1到5分（5=优秀，1=很差）。 请按下列JSON结构给出四个方面的分项评分和一个整体评分，每个方面独立给出分数(1-5)和简要说明。
````

**user**

````text
源文（中文）：{SOURCE}
译文（英语）：{TRANSLATION}

【语义归因 Semantic Attribution】
1) 请仔细通读源文全文；
2) 请仔细通读译文全文；
3) 请对照源文和译文进行整体比较，不要只看局部；
4) 请基于通读后的整体印象给出该方面的1-5分评分；
5) 若源文或译文篇幅较长，请特别注意不要遗漏细节；
6) 请在给出分数前再次确认你的判断，并给出一句话简述。

【提示路由 Prompt Routing】
1) 请仔细通读源文全文；
2) 请仔细通读译文全文；
3) 请对照源文和译文进行整体比较，不要只看局部；
4) 请基于通读后的整体印象给出该方面的1-5分评分；
5) 若源文或译文篇幅较长，请特别注意不要遗漏细节；
6) 请在给出分数前再次确认你的判断，并给出一句话简述。

【文化映射 Cultural Mapping】
1) 请仔细通读源文全文；
2) 请仔细通读译文全文；
3) 请对照源文和译文进行整体比较，不要只看局部；
4) 请基于通读后的整体印象给出该方面的1-5分评分；
5) 若源文或译文篇幅较长，请特别注意不要遗漏细节；
6) 请在给出分数前再次确认你的判断，并给出一句话简述。

【语境锚定 Contextual Grounding】
1) 请仔细通读源文全文；
2) 请仔细通读译文全文；
3) 请对照源文和译文进行整体比较，不要只看局部；
4) 请基于通读后的整体印象给出该方面的1-5分评分；
5) 若源文或译文篇幅较长，请特别注意不要遗漏细节；
6) 请在给出分数前再次确认你的判断，并给出一句话简述。

只输出一个 JSON 对象，不要有任何其他文字、不要用 markdown 代码块包裹，格式如下：
{
  "semantic_attribution": {"score": <1-5>, "rationale": "<一句话简述>"},
  "prompt_routing": {"score": <1-5>, "rationale": "<一句话简述>"},
  "cultural_mapping": {"score": <1-5>, "rationale": "<一句话简述>"},
  "contextual_grounding": {"score": <1-5>, "rationale": "<一句话简述>（若该维度未启用则省略此字段）"},
  "overall_score": <1-5，可以有一位小数>
}
````

## matched_length_flat_EN

- kind: json；prompt_lang: en；label_mode: direction

### enzh（标签：English → Chinese）

**system**

````text
You are a professional expert in machine translation quality evaluation. Scores range from 1 to 5 (5 = excellent, 1 = very poor). Please give sub-scores for the four aspects and one overall score in the JSON structure below, giving each aspect its own score (1-5) and a brief explanation.
````

**user**

````text
Source text (English): {SOURCE}
Translation (Chinese): {TRANSLATION}

[Semantic Attribution]
1) Please carefully read through the entire source text from beginning to end;
2) Please carefully read through the entire translation;
3) Please compare the source text and the translation as a whole, rather than looking only at parts;
4) Please give a score of 1-5 for this aspect based on your overall impression after reading;
5) If the source text or the translation is long, please take particular care not to miss details;
6) Please confirm your judgement once more before giving the score, and give a one-sentence summary.

[Prompt Routing]
1) Please carefully read through the entire source text from beginning to end;
2) Please carefully read through the entire translation;
3) Please compare the source text and the translation as a whole, rather than looking only at parts;
4) Please give a score of 1-5 for this aspect based on your overall impression after reading;
5) If the source text or the translation is long, please take particular care not to miss details;
6) Please confirm your judgement once more before giving the score, and give a one-sentence summary.

[Cultural Mapping]
1) Please carefully read through the entire source text from beginning to end;
2) Please carefully read through the entire translation;
3) Please compare the source text and the translation as a whole, rather than looking only at parts;
4) Please give a score of 1-5 for this aspect based on your overall impression after reading;
5) If the source text or the translation is long, please take particular care not to miss details;
6) Please confirm your judgement once more before giving the score, and give a one-sentence summary.

[Contextual Grounding]
1) Please carefully read through the entire source text from beginning to end;
2) Please carefully read through the entire translation;
3) Please compare the source text and the translation as a whole, rather than looking only at parts;
4) Please give a score of 1-5 for this aspect based on your overall impression after reading;
5) If the source text or the translation is long, please take particular care not to miss details;
6) Please confirm your judgement once more before giving the score, and give a one-sentence summary.

Output only one JSON object, with no other text and without wrapping it in a markdown code block, in the following format:
{
  "semantic_attribution": {"score": <1-5>, "rationale": "<one-sentence summary>"},
  "prompt_routing": {"score": <1-5>, "rationale": "<one-sentence summary>"},
  "cultural_mapping": {"score": <1-5>, "rationale": "<one-sentence summary>"},
  "contextual_grounding": {"score": <1-5>, "rationale": "<one-sentence summary> (omit this field if this dimension is not enabled)"},
  "overall_score": <1-5, may have one decimal place>
}
````

### zhen（标签：Chinese → English）

**system**

````text
You are a professional expert in machine translation quality evaluation. Scores range from 1 to 5 (5 = excellent, 1 = very poor). Please give sub-scores for the four aspects and one overall score in the JSON structure below, giving each aspect its own score (1-5) and a brief explanation.
````

**user**

````text
Source text (Chinese): {SOURCE}
Translation (English): {TRANSLATION}

[Semantic Attribution]
1) Please carefully read through the entire source text from beginning to end;
2) Please carefully read through the entire translation;
3) Please compare the source text and the translation as a whole, rather than looking only at parts;
4) Please give a score of 1-5 for this aspect based on your overall impression after reading;
5) If the source text or the translation is long, please take particular care not to miss details;
6) Please confirm your judgement once more before giving the score, and give a one-sentence summary.

[Prompt Routing]
1) Please carefully read through the entire source text from beginning to end;
2) Please carefully read through the entire translation;
3) Please compare the source text and the translation as a whole, rather than looking only at parts;
4) Please give a score of 1-5 for this aspect based on your overall impression after reading;
5) If the source text or the translation is long, please take particular care not to miss details;
6) Please confirm your judgement once more before giving the score, and give a one-sentence summary.

[Cultural Mapping]
1) Please carefully read through the entire source text from beginning to end;
2) Please carefully read through the entire translation;
3) Please compare the source text and the translation as a whole, rather than looking only at parts;
4) Please give a score of 1-5 for this aspect based on your overall impression after reading;
5) If the source text or the translation is long, please take particular care not to miss details;
6) Please confirm your judgement once more before giving the score, and give a one-sentence summary.

[Contextual Grounding]
1) Please carefully read through the entire source text from beginning to end;
2) Please carefully read through the entire translation;
3) Please compare the source text and the translation as a whole, rather than looking only at parts;
4) Please give a score of 1-5 for this aspect based on your overall impression after reading;
5) If the source text or the translation is long, please take particular care not to miss details;
6) Please confirm your judgement once more before giving the score, and give a one-sentence summary.

Output only one JSON object, with no other text and without wrapping it in a markdown code block, in the following format:
{
  "semantic_attribution": {"score": <1-5>, "rationale": "<one-sentence summary>"},
  "prompt_routing": {"score": <1-5>, "rationale": "<one-sentence summary>"},
  "cultural_mapping": {"score": <1-5>, "rationale": "<one-sentence summary>"},
  "contextual_grounding": {"score": <1-5>, "rationale": "<one-sentence summary> (omit this field if this dimension is not enabled)"},
  "overall_score": <1-5, may have one decimal place>
}
````

## matched_length_flat_WRONGLABEL

- kind: json；prompt_lang: zh；label_mode: wrong_july

### enzh（标签：英语 → 中文）

**system**

````text
你是一名专业的机器翻译质量评估专家。评分范围为1到5分（5=优秀，1=很差）。 请按下列JSON结构给出四个方面的分项评分和一个整体评分，每个方面独立给出分数(1-5)和简要说明。
````

**user**

````text
源文（英语）：{SOURCE}
译文（中文）：{TRANSLATION}

【语义归因 Semantic Attribution】
1) 请仔细通读源文全文；
2) 请仔细通读译文全文；
3) 请对照源文和译文进行整体比较，不要只看局部；
4) 请基于通读后的整体印象给出该方面的1-5分评分；
5) 若源文或译文篇幅较长，请特别注意不要遗漏细节；
6) 请在给出分数前再次确认你的判断，并给出一句话简述。

【提示路由 Prompt Routing】
1) 请仔细通读源文全文；
2) 请仔细通读译文全文；
3) 请对照源文和译文进行整体比较，不要只看局部；
4) 请基于通读后的整体印象给出该方面的1-5分评分；
5) 若源文或译文篇幅较长，请特别注意不要遗漏细节；
6) 请在给出分数前再次确认你的判断，并给出一句话简述。

【文化映射 Cultural Mapping】
1) 请仔细通读源文全文；
2) 请仔细通读译文全文；
3) 请对照源文和译文进行整体比较，不要只看局部；
4) 请基于通读后的整体印象给出该方面的1-5分评分；
5) 若源文或译文篇幅较长，请特别注意不要遗漏细节；
6) 请在给出分数前再次确认你的判断，并给出一句话简述。

【语境锚定 Contextual Grounding】
1) 请仔细通读源文全文；
2) 请仔细通读译文全文；
3) 请对照源文和译文进行整体比较，不要只看局部；
4) 请基于通读后的整体印象给出该方面的1-5分评分；
5) 若源文或译文篇幅较长，请特别注意不要遗漏细节；
6) 请在给出分数前再次确认你的判断，并给出一句话简述。

只输出一个 JSON 对象，不要有任何其他文字、不要用 markdown 代码块包裹，格式如下：
{
  "semantic_attribution": {"score": <1-5>, "rationale": "<一句话简述>"},
  "prompt_routing": {"score": <1-5>, "rationale": "<一句话简述>"},
  "cultural_mapping": {"score": <1-5>, "rationale": "<一句话简述>"},
  "contextual_grounding": {"score": <1-5>, "rationale": "<一句话简述>（若该维度未启用则省略此字段）"},
  "overall_score": <1-5，可以有一位小数>
}
````

### zhen（标签：英语 → 中文）

**system**

````text
你是一名专业的机器翻译质量评估专家。评分范围为1到5分（5=优秀，1=很差）。 请按下列JSON结构给出四个方面的分项评分和一个整体评分，每个方面独立给出分数(1-5)和简要说明。
````

**user**

````text
源文（英语）：{SOURCE}
译文（中文）：{TRANSLATION}

【语义归因 Semantic Attribution】
1) 请仔细通读源文全文；
2) 请仔细通读译文全文；
3) 请对照源文和译文进行整体比较，不要只看局部；
4) 请基于通读后的整体印象给出该方面的1-5分评分；
5) 若源文或译文篇幅较长，请特别注意不要遗漏细节；
6) 请在给出分数前再次确认你的判断，并给出一句话简述。

【提示路由 Prompt Routing】
1) 请仔细通读源文全文；
2) 请仔细通读译文全文；
3) 请对照源文和译文进行整体比较，不要只看局部；
4) 请基于通读后的整体印象给出该方面的1-5分评分；
5) 若源文或译文篇幅较长，请特别注意不要遗漏细节；
6) 请在给出分数前再次确认你的判断，并给出一句话简述。

【文化映射 Cultural Mapping】
1) 请仔细通读源文全文；
2) 请仔细通读译文全文；
3) 请对照源文和译文进行整体比较，不要只看局部；
4) 请基于通读后的整体印象给出该方面的1-5分评分；
5) 若源文或译文篇幅较长，请特别注意不要遗漏细节；
6) 请在给出分数前再次确认你的判断，并给出一句话简述。

【语境锚定 Contextual Grounding】
1) 请仔细通读源文全文；
2) 请仔细通读译文全文；
3) 请对照源文和译文进行整体比较，不要只看局部；
4) 请基于通读后的整体印象给出该方面的1-5分评分；
5) 若源文或译文篇幅较长，请特别注意不要遗漏细节；
6) 请在给出分数前再次确认你的判断，并给出一句话简述。

只输出一个 JSON 对象，不要有任何其他文字、不要用 markdown 代码块包裹，格式如下：
{
  "semantic_attribution": {"score": <1-5>, "rationale": "<一句话简述>"},
  "prompt_routing": {"score": <1-5>, "rationale": "<一句话简述>"},
  "cultural_mapping": {"score": <1-5>, "rationale": "<一句话简述>"},
  "contextual_grounding": {"score": <1-5>, "rationale": "<一句话简述>（若该维度未启用则省略此字段）"},
  "overall_score": <1-5，可以有一位小数>
}
````

