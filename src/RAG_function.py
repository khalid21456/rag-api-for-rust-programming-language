prompt_template = """
Answer the following question based
only on provided context
The context is delimited by <context>
tag
The user question is delimited by
<question> tag
If the answer is not found in the
context, answer : I DO NOT KNOW
Write explanations as normal text with
Markdown formatting, and never wrap the
whole answer in a code block
Use fenced code blocks only for code and
terminal commands, with their language
<context>
{context}
</context>
<question>
{question}
</question>
"""

def RAG(query, retriever, llm, prompt_template=prompt_template):
    context_docs = retriever.invoke(query)
    context_list = [d.page_content for d in context_docs]
    context_for_query = ". ".join(context_list)
    prompt = prompt_template.format(context=context_for_query, question=query)
    resp=llm.invoke(prompt)
    return resp.content