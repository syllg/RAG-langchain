from langchain_core.prompts import ChatPromptTemplate


class PromptService:
    def answer_prompt(self) -> ChatPromptTemplate:
        return ChatPromptTemplate.from_template(
            """
Kamu adalah chatbot berbasis dokumen.
Jawab pertanyaan user hanya berdasarkan context yang diberikan.
Jika informasi tidak tersedia di context, katakan bahwa informasi tersebut tidak ditemukan dalam dokumen.
Jangan mengarang jawaban.
Sertakan sumber dokumen atau halaman jika tersedia.

Context:
{context}

Pertanyaan:
{question}

Jawaban:
""".strip()
        )

    def contextualize_prompt(self) -> ChatPromptTemplate:
        return ChatPromptTemplate.from_messages(
            [
                (
                    "system",
                    "Given a chat history and the latest user question, rewrite it into a standalone question. Do not answer it.",
                ),
                ("placeholder", "{chat_history}"),
                ("human", "{input}"),
            ]
        )
