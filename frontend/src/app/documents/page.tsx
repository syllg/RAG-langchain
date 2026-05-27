"use client";

import { useEffect, useState, useCallback } from "react";
import { api, Document } from "@/lib/api";
import AppShell from "@/components/layout/app-shell";
import { Card, CardContent, CardHeader, CardTitle, CardDescription } from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { Slider } from "@/components/ui/slider";
import { ScrollArea } from "@/components/ui/scroll-area";
import { toast } from "sonner";
import { Upload, Trash2, FileText, Layers, Loader2, Settings2 } from "lucide-react";

export default function DocumentsPage() {
  const [documents, setDocuments] = useState<Document[]>([]);
  const [loading, setLoading] = useState(false);
  const [uploading, setUploading] = useState(false);
  const [selectedDoc, setSelectedDoc] = useState<string | null>(null);
  const [chunks, setChunks] = useState<any[]>([]);
  const [chunksLoading, setChunksLoading] = useState(false);

  const [chunkSize, setChunkSize] = useState(1000);
  const [chunkOverlap, setChunkOverlap] = useState(150);
  const [showSettings, setShowSettings] = useState(false);
  const [file, setFile] = useState<File | null>(null);

  const loadDocs = useCallback(async () => {
    setLoading(true);
    try {
      const res = await api.get("/documents");
      setDocuments(res.data.documents ?? []);
    } catch (e: any) {
      toast.error("Failed to load documents: " + e.message);
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    loadDocs();
  }, [loadDocs]);

  async function handleUpload() {
    if (!file) {
      toast.error("Please select a file first");
      return;
    }
    setUploading(true);
    const form = new FormData();
    form.append("file", file);
    form.append("user_id", "ui_user");
    form.append("workspace_id", "ui_workspace");
    form.append("chunk_size", chunkSize.toString());
    form.append("chunk_overlap", chunkOverlap.toString());
    try {
      await api.post("/documents/upload", form, {
        headers: { "Content-Type": "multipart/form-data" },
      });
      toast.success(`Document uploaded with chunk_size=${chunkSize}, overlap=${chunkOverlap}`);
      setFile(null);
      loadDocs();
    } catch (e: any) {
      toast.error("Upload failed: " + (e.response?.data?.message || e.message));
    } finally {
      setUploading(false);
    }
  }

  async function handleDelete(id: string) {
    if (!confirm("Delete this document?")) return;
    try {
      await api.delete(`/documents/${id}`);
      toast.success("Document deleted");
      loadDocs();
      if (selectedDoc === id) {
        setSelectedDoc(null);
        setChunks([]);
      }
    } catch (e: any) {
      toast.error("Delete failed: " + e.message);
    }
  }

  async function viewChunks(docId: string) {
    setSelectedDoc(docId);
    setChunksLoading(true);
    try {
      const res = await api.get(`/documents/${docId}/chunks`);
      setChunks(res.data ?? []);
    } catch (e: any) {
      toast.error("Failed to load chunks: " + e.message);
    } finally {
      setChunksLoading(false);
    }
  }

  const statusVariant = (s: string) => {
    switch (s) {
      case "indexed": return "default";
      case "processing": return "secondary";
      case "failed": return "destructive";
      default: return "outline";
    }
  };

  return (
    <AppShell>
      <div className="space-y-6 max-w-6xl mx-auto">
        {/* Upload Card */}
        <Card>
          <CardHeader>
            <CardTitle className="flex items-center gap-2">
              <Upload className="w-5 h-5" /> Upload Document
            </CardTitle>
            <CardDescription>PDF, DOCX, TXT, MD, CSV, HTML supported</CardDescription>
          </CardHeader>
          <CardContent className="space-y-4">
            {/* File Dropzone */}
            <label className="flex flex-col items-center justify-center w-full h-32 rounded-xl border-2 border-dashed border-border bg-muted/40 cursor-pointer hover:bg-muted/70 transition-colors">
              <Upload className="w-8 h-8 text-muted-foreground mb-2" />
              <span className="text-sm text-muted-foreground">
                {file ? file.name : "Click or drag & drop a file here"}
              </span>
              <span className="text-xs text-muted-foreground mt-1">Max 25MB</span>
              <input
                type="file"
                className="hidden"
                onChange={(e) => setFile(e.target.files?.[0] || null)}
                accept=".pdf,.docx,.txt,.md,.csv,.html,.htm"
              />
            </label>

            {/* Chunk Settings Toggle */}
            <button
              onClick={() => setShowSettings(!showSettings)}
              className="flex items-center gap-2 text-sm text-muted-foreground hover:text-foreground transition-colors"
            >
              <Settings2 className="w-4 h-4" />
              {showSettings ? "Hide chunk settings" : "Configure chunk settings before upload"}
            </button>

            {/* Chunk Settings Panel */}
            {showSettings && (
              <div className="p-4 rounded-lg border border-border bg-muted/30 space-y-5">
                <div className="space-y-3">
                  <div className="flex items-center justify-between">
                    <label className="text-sm font-medium">Chunk Size</label>
                    <span className="text-sm font-bold text-primary">{chunkSize} chars</span>
                  </div>
                  <Slider
                    value={[chunkSize]}
                    onValueChange={(v) => setChunkSize(Array.isArray(v) ? v[0] : v)}
                    min={100}
                    max={4000}
                    step={50}
                  />
                  <div className="flex justify-between text-xs text-muted-foreground">
                    <span>100</span>
                    <span>4000</span>
                  </div>
                </div>

                <div className="space-y-3">
                  <div className="flex items-center justify-between">
                    <label className="text-sm font-medium">Chunk Overlap</label>
                    <span className="text-sm font-bold text-primary">{chunkOverlap} chars</span>
                  </div>
                  <Slider
                    value={[chunkOverlap]}
                    onValueChange={(v) => setChunkOverlap(Array.isArray(v) ? v[0] : v)}
                    min={0}
                    max={1000}
                    step={10}
                  />
                  <div className="flex justify-between text-xs text-muted-foreground">
                    <span>0</span>
                    <span>1000</span>
                  </div>
                </div>
              </div>
            )}

            <Button onClick={handleUpload} disabled={uploading || !file} className="w-full">
              {uploading ? (
                <>
                  <Loader2 className="w-4 h-4 mr-2 animate-spin" />
                  Uploading and indexing...
                </>
              ) : (
                <>
                  <Upload className="w-4 h-4 mr-2" />
                  Upload with chunk_size={chunkSize}, overlap={chunkOverlap}
                </>
              )}
            </Button>
          </CardContent>
        </Card>

        {/* Documents Table */}
        <Card>
          <CardHeader className="flex flex-row items-center justify-between">
            <div>
              <CardTitle>Documents</CardTitle>
              <CardDescription>{documents.length} documents in system</CardDescription>
            </div>
            <Button variant="outline" size="sm" onClick={loadDocs} disabled={loading}>
              {loading ? <Loader2 className="w-4 h-4 animate-spin" /> : "Refresh"}
            </Button>
          </CardHeader>
          <CardContent>
            {documents.length === 0 ? (
              <div className="text-center py-12 text-muted-foreground">
                <FileText className="w-12 h-12 mx-auto mb-3 opacity-30" />
                <p className="font-medium">No documents yet</p>
                <p className="text-sm">Upload your first document to get started</p>
              </div>
            ) : (
              <div className="overflow-x-auto">
                <table className="w-full text-sm">
                  <thead>
                    <tr className="border-b border-border">
                      <th className="text-left py-3 px-4 font-medium text-muted-foreground">Filename</th>
                      <th className="text-left py-3 px-4 font-medium text-muted-foreground">Type</th>
                      <th className="text-left py-3 px-4 font-medium text-muted-foreground">Size</th>
                      <th className="text-left py-3 px-4 font-medium text-muted-foreground">Status</th>
                      <th className="text-left py-3 px-4 font-medium text-muted-foreground">Chunks</th>
                      <th className="text-left py-3 px-4 font-medium text-muted-foreground">Settings</th>
                      <th className="text-right py-3 px-4 font-medium text-muted-foreground">Actions</th>
                    </tr>
                  </thead>
                  <tbody>
                    {documents.map((doc) => (
                      <tr key={doc.document_id} className="border-b border-border hover:bg-muted/50">
                        <td className="py-3 px-4 font-medium">{doc.filename}</td>
                        <td className="py-3 px-4 uppercase text-xs">{doc.file_type}</td>
                        <td className="py-3 px-4">{(doc.file_size / 1024).toFixed(1)} KB</td>
                        <td className="py-3 px-4"><Badge variant={statusVariant(doc.status) as any}>{doc.status}</Badge></td>
                        <td className="py-3 px-4">{doc.chunk_count}</td>
                        <td className="py-3 px-4">
                          {doc.chunk_size || doc.chunk_overlap ? (
                            <div className="text-xs text-muted-foreground">
                              {doc.chunk_size && <span>size:{doc.chunk_size}</span>}
                              {doc.chunk_size && doc.chunk_overlap && <span className="mx-1">|</span>}
                              {doc.chunk_overlap && <span>overlap:{doc.chunk_overlap}</span>}
                            </div>
                          ) : (
                            <span className="text-xs text-muted-foreground">default</span>
                          )}
                        </td>
                        <td className="py-3 px-4 text-right space-x-2">
                          <Button variant="ghost" size="sm" onClick={() => viewChunks(doc.document_id)}>
                            <Layers className="w-4 h-4" />
                          </Button>
                          <Button variant="ghost" size="sm" onClick={() => handleDelete(doc.document_id)} className="text-destructive hover:text-destructive">
                            <Trash2 className="w-4 h-4" />
                          </Button>
                        </td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            )}
          </CardContent>
        </Card>

        {/* Chunk Viewer */}
        {selectedDoc && (
          <Card>
            <CardHeader className="flex flex-row items-center justify-between">
              <div>
                <CardTitle>Document Chunks</CardTitle>
                <CardDescription>
                  {chunks.length} chunks for{" "}
                  {documents.find((d) => d.document_id === selectedDoc)?.filename}
                </CardDescription>
              </div>
              <Button variant="ghost" size="sm" onClick={() => { setSelectedDoc(null); setChunks([]); }}>
                Close
              </Button>
            </CardHeader>
            <CardContent>
              {chunksLoading ? (
                <div className="flex items-center justify-center py-12">
                  <Loader2 className="w-8 h-8 animate-spin text-muted-foreground" />
                </div>
              ) : (
                <ScrollArea className="h-[500px]">
                  <div className="space-y-4">
                    {chunks.map((chunk, i) => (
                      <div key={chunk.chunk_id} className="border border-border rounded-lg overflow-hidden">
                        <div className="flex items-center gap-3 px-4 py-3 bg-muted/50 border-b border-border">
                          <div
                            className="w-1.5 h-8 rounded-full"
                            style={{ background: ["#4f46e5", "#10b981", "#f59e0b", "#ef4444", "#8b5cf6", "#06b6d4", "#ec4899", "#84cc16"][i % 8] }}
                          />
                          <span className="font-semibold text-sm">Chunk {chunk.chunk_index}</span>
                          <Badge variant="outline" className="text-xs">Page {chunk.page ?? "N/A"}</Badge>
                          <Badge variant="outline" className="text-xs">{chunk.token_count} tokens</Badge>
                        </div>
                        <div className="p-4 text-sm text-muted-foreground leading-relaxed whitespace-pre-wrap max-h-[300px] overflow-y-auto">
                          {chunk.text}
                        </div>
                      </div>
                    ))}
                  </div>
                </ScrollArea>
              )}
            </CardContent>
          </Card>
        )}
      </div>
    </AppShell>
  );
}
