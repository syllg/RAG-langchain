"use client";

import { useEffect, useState, useRef } from "react";
import { api, Document } from "@/lib/api";
import AppShell from "@/components/layout/app-shell";
import { Card, CardContent, CardHeader, CardTitle, CardDescription } from "@/components/ui/card";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Badge } from "@/components/ui/badge";
import { ScrollArea } from "@/components/ui/scroll-area";
import { toast } from "sonner";
import { Send, Bot, User, Loader2, AlertCircle } from "lucide-react";

interface ChatMessage {
  role: "user" | "assistant";
  content: string;
  sources?: any[];
}

export default function ChatPage() {
  const [documents, setDocuments] = useState<Document[]>([]);
  const [selectedDoc, setSelectedDoc] = useState<string>("");
  const [messages, setMessages] = useState<ChatMessage[]>([
    {
      role: "assistant",
      content: "Halo! Saya siap membantu. Ajukan pertanyaan tentang dokumen yang sudah di-upload.",
    },
  ]);
  const [input, setInput] = useState("");
  const [loading, setLoading] = useState(false);
  const [sessionId, setSessionId] = useState<string | null>(null);
  const [error, setError] = useState<string | null>(null);
  const messagesEndRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    api.get("/documents")
      .then((res) => {
        console.log("[Chat] Documents loaded:", res.data.documents?.length || 0);
        setDocuments(res.data.documents ?? []);
      })
      .catch((err) => {
        console.error("[Chat] Failed to load documents:", err);
      });
  }, []);

  useEffect(() => {
    messagesEndRef.current?.scrollIntoView({ behavior: "smooth" });
  }, [messages, loading]);

  async function sendMessage() {
    if (!input.trim() || loading) return;
    const userMsg = input.trim();
    setInput("");
    setError(null);
    setMessages((prev) => [...prev, { role: "user", content: userMsg }]);
    setLoading(true);

    console.log("[Chat] Sending message:", userMsg);
    console.log("[Chat] Session:", sessionId);
    console.log("[Chat] Document filter:", selectedDoc || "all");

    try {
      const payload = {
        user_id: "ui_user",
        workspace_id: "ui_workspace",
        query: userMsg,
        document_ids: selectedDoc ? [selectedDoc] : null,
        session_id: sessionId,
      };
      console.log("[Chat] Payload:", payload);

      const res = await api.post("/chat", payload);
      const data = res.data;
      console.log("[Chat] Response:", data);

      setSessionId(data.session_id);
      setMessages((prev) => [
        ...prev,
        {
          role: "assistant",
          content: data.answer || "No answer",
          sources: data.sources || [],
        },
      ]);
    } catch (e: any) {
      console.error("[Chat] Error:", e);
      const msg = e.response?.data?.message || e.response?.data?.detail || e.message || "Unknown error";
      setError(msg);
      toast.error("Chat failed: " + msg);
      setMessages((prev) => [
        ...prev,
        {
          role: "assistant",
          content: "Maaf, terjadi kesalahan: " + msg,
        },
      ]);
    } finally {
      setLoading(false);
    }
  }

  return (
    <AppShell>
      <div className="max-w-4xl mx-auto space-y-4">
        <Card>
          <CardHeader>
            <CardTitle className="flex items-center gap-2">
              <Bot className="w-5 h-5" /> Chat Test
            </CardTitle>
            <CardDescription>Test RAG retrieval and answering</CardDescription>
          </CardHeader>
          <CardContent>
            <div className="flex items-center gap-3">
              <span className="text-sm text-muted-foreground whitespace-nowrap">Document filter:</span>
              <select
                className="flex-1 h-9 rounded-md border border-input bg-transparent px-3 py-1 text-sm shadow-sm"
                value={selectedDoc}
                onChange={(e) => setSelectedDoc(e.target.value)}
              >
                <option value="">All documents</option>
                {documents.map((d) => (
                  <option key={d.document_id} value={d.document_id}>
                    {d.filename}
                  </option>
                ))}
              </select>
            </div>
            {documents.length === 0 && (
              <div className="mt-3 flex items-center gap-2 text-sm text-amber-600">
                <AlertCircle className="w-4 h-4" />
                <span>No documents found. Upload a document first in the Documents tab.</span>
              </div>
            )}
          </CardContent>
        </Card>

        <Card className="flex flex-col" style={{ height: "calc(100vh - 280px)" }}>
          <ScrollArea className="flex-1 p-4">
            <div className="space-y-4">
              {messages.map((msg, i) => (
                <div
                  key={i}
                  className={`flex ${msg.role === "user" ? "justify-end" : "justify-start"}`}
                >
                  <div
                    className={`max-w-[80%] rounded-2xl px-5 py-3 text-sm leading-relaxed ${
                      msg.role === "user"
                        ? "bg-primary text-primary-foreground rounded-br-sm"
                        : msg.content.startsWith("Maaf, terjadi kesalahan")
                        ? "bg-red-50 text-red-900 rounded-bl-sm border border-red-200"
                        : "bg-muted text-foreground rounded-bl-sm border border-border"
                    }`}
                  >
                    <div className="flex items-center gap-2 mb-1">
                      {msg.role === "assistant" ? (
                        <Bot className="w-4 h-4" />
                      ) : (
                        <User className="w-4 h-4" />
                      )}
                      <span className="font-semibold text-xs opacity-70">
                        {msg.role === "user" ? "You" : "Assistant"}
                      </span>
                    </div>
                    <p className="whitespace-pre-wrap">{msg.content}</p>
                    {msg.sources && msg.sources.length > 0 && (
                      <div className="mt-3 pt-3 border-t border-border/50">
                        <p className="text-xs font-semibold mb-2 opacity-60">Sources:</p>
                        <div className="flex flex-wrap gap-2">
                          {msg.sources.map((src: any, idx: number) => (
                            <Badge key={idx} variant="outline" className="text-xs">
                              #{src.chunk_index} {src.filename} (p{src.page ?? "?"})
                            </Badge>
                          ))}
                        </div>
                      </div>
                    )}
                  </div>
                </div>
              ))}
              {loading && (
                <div className="flex justify-start">
                  <div className="bg-muted rounded-2xl rounded-bl-sm px-5 py-3 border border-border">
                    <Loader2 className="w-4 h-4 animate-spin text-muted-foreground" />
                  </div>
                </div>
              )}
              <div ref={messagesEndRef} />
            </div>
          </ScrollArea>
          <div className="p-4 border-t border-border flex gap-3">
            <Input
              placeholder="Tulis pertanyaan..."
              value={input}
              onChange={(e) => setInput(e.target.value)}
              onKeyDown={(e) => e.key === "Enter" && sendMessage()}
              className="flex-1"
            />
            <Button onClick={sendMessage} disabled={loading || !input.trim()}>
              <Send className="w-4 h-4" />
            </Button>
          </div>
        </Card>
      </div>
    </AppShell>
  );
}
