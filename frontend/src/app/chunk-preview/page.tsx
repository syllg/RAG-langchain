"use client";

import { useState } from "react";
import { api, ChunkPreviewResult } from "@/lib/api";
import AppShell from "@/components/layout/app-shell";
import { Card, CardContent, CardHeader, CardTitle, CardDescription } from "@/components/ui/card";
import { Slider } from "@/components/ui/slider";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { ScrollArea } from "@/components/ui/scroll-area";
import { toast } from "sonner";
import { Upload, Scissors, Loader2, FileText } from "lucide-react";

export default function ChunkPreviewPage() {
  const [chunkSize, setChunkSize] = useState(1000);
  const [chunkOverlap, setChunkOverlap] = useState(150);
  const [file, setFile] = useState<File | null>(null);
  const [loading, setLoading] = useState(false);
  const [result, setResult] = useState<ChunkPreviewResult | null>(null);

  function handleFileChange(e: React.ChangeEvent<HTMLInputElement>) {
    const f = e.target.files?.[0];
    if (f) setFile(f);
  }

  async function runPreview() {
    if (!file) {
      toast.error("Please select a file first");
      return;
    }
    setLoading(true);
    setResult(null);
    const form = new FormData();
    form.append("file", file);
    form.append("chunk_size", chunkSize.toString());
    form.append("chunk_overlap", chunkOverlap.toString());
    try {
      const res = await api.post("/chunk-preview", form, {
        headers: { "Content-Type": "multipart/form-data" },
      });
      setResult(res.data);
      toast.success(`Generated ${res.data.total_chunks} chunks`);
    } catch (e: any) {
      toast.error("Preview failed: " + (e.response?.data?.message || e.message));
    } finally {
      setLoading(false);
    }
  }

  const colors = [
    "#4f46e5", "#10b981", "#f59e0b", "#ef4444",
    "#8b5cf6", "#06b6d4", "#ec4899", "#84cc16",
  ];

  return (
    <AppShell>
      <div className="max-w-7xl mx-auto">
        <div className="grid grid-cols-1 lg:grid-cols-12 gap-6">
          {/* Left Panel - Settings */}
          <div className="lg:col-span-4 space-y-6 lg:sticky lg:top-6 lg:self-start">
            <Card>
              <CardHeader>
                <CardTitle className="flex items-center gap-2">
                  <Scissors className="w-5 h-5" /> Chunk Settings
                </CardTitle>
                <CardDescription>Configure how text is split</CardDescription>
              </CardHeader>
              <CardContent className="space-y-6">
                {/* Chunk Size */}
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

                {/* Chunk Overlap */}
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

                {/* File Upload */}
                <div>
                  <label className="flex flex-col items-center justify-center w-full h-32 rounded-xl border-2 border-dashed border-border bg-muted/40 cursor-pointer hover:bg-muted/70 transition-colors">
                    <Upload className="w-8 h-8 text-muted-foreground mb-2" />
                    <span className="text-sm text-muted-foreground">
                      {file ? file.name : "Click to select a file"}
                    </span>
                    <span className="text-xs text-muted-foreground mt-1">
                      Preview only, no indexing
                    </span>
                    <input type="file" className="hidden" onChange={handleFileChange} accept=".pdf,.docx,.txt,.md,.csv,.html,.htm" />
                  </label>
                </div>

                <Button
                  className="w-full"
                  onClick={runPreview}
                  disabled={loading || !file}
                >
                  {loading ? (
                    <>
                      <Loader2 className="w-4 h-4 mr-2 animate-spin" />
                      Processing...
                    </>
                  ) : (
                    <>
                      <Scissors className="w-4 h-4 mr-2" />
                      Run Chunk Preview
                    </>
                  )}
                </Button>
              </CardContent>
            </Card>

            {/* Stats Card */}
            {result && (
              <Card>
                <CardHeader>
                  <CardTitle>Preview Stats</CardTitle>
                </CardHeader>
                <CardContent>
                  <div className="grid grid-cols-2 gap-4">
                    <div className="text-center p-4 bg-muted/50 rounded-lg">
                      <p className="text-2xl font-bold text-primary">{result.total_chunks}</p>
                      <p className="text-xs text-muted-foreground mt-1 uppercase tracking-wide font-semibold">Chunks</p>
                    </div>
                    <div className="text-center p-4 bg-muted/50 rounded-lg">
                      <p className="text-2xl font-bold text-primary">{(result.file_size / 1024).toFixed(1)}</p>
                      <p className="text-xs text-muted-foreground mt-1 uppercase tracking-wide font-semibold">KB</p>
                    </div>
                  </div>
                </CardContent>
              </Card>
            )}
          </div>

          {/* Right Panel - Results */}
          <div className="lg:col-span-8">
            {result ? (
              <Card>
                <CardHeader>
                  <CardTitle>Chunk Visualization</CardTitle>
                  <CardDescription>
                    {result.total_chunks} chunks generated from{" "}
                    <span className="font-medium">{result.filename}</span>
                  </CardDescription>
                </CardHeader>
                <CardContent>
                  <ScrollArea className="h-[calc(100vh-280px)]">
                    <div className="space-y-4">
                      {result.chunks.map((chunk, i) => {
                        const color = colors[i % colors.length];
                        return (
                          <div
                            key={chunk.chunk_index}
                            className="border border-border rounded-lg overflow-hidden hover:shadow-md transition-shadow"
                          >
                            <div className="flex items-center gap-3 px-4 py-3 bg-muted/50 border-b border-border">
                              <div
                                className="w-1.5 h-8 rounded-full flex-shrink-0"
                                style={{ background: color }}
                              />
                              <span className="font-semibold text-sm min-w-[80px]">
                                Chunk {chunk.chunk_index}
                              </span>
                              <Badge variant="outline" className="text-xs">
                                Page {chunk.page ?? "N/A"}
                              </Badge>
                              <Badge variant="outline" className="text-xs">
                                {chunk.char_count} chars
                              </Badge>
                            </div>
                            <div className="p-4 text-sm text-muted-foreground leading-relaxed whitespace-pre-wrap max-h-[300px] overflow-y-auto">
                              {chunk.text}
                            </div>
                          </div>
                        );
                      })}
                    </div>
                  </ScrollArea>
                </CardContent>
              </Card>
            ) : (
              <div className="flex flex-col items-center justify-center h-[400px] text-muted-foreground">
                <FileText className="w-16 h-16 mb-4 opacity-20" />
                <p className="font-medium text-lg">Chunk Preview</p>
                <p className="text-sm max-w-md text-center mt-2">
                  Select a file and configure chunk settings, then click "Run Chunk Preview" to see how your document is split into chunks.
                </p>
              </div>
            )}
          </div>
        </div>
      </div>
    </AppShell>
  );
}
