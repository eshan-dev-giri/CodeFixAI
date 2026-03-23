import { useState, useRef, useEffect } from "react";
import { conversationAPI } from "@/services/api";
import { settingsAPI } from "@/services/api";
import { Textarea } from "@/components/ui/textarea";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from "@/components/ui/select";
import { ScrollArea } from "@/components/ui/scroll-area";
import MarkdownRenderer from "@/components/MarkdownRenderer";
import { Code2, Sparkles, Loader2, Trash2, Plus, Send, Download, User, Bot } from "lucide-react";
import { toast } from "sonner";

const LANGUAGES = [
  { value: "any", label: "Auto Detect" },
  { value: "javascript", label: "JavaScript" },
  { value: "typescript", label: "TypeScript" },
  { value: "python", label: "Python" },
  { value: "java", label: "Java" },
  { value: "go", label: "Go" },
  { value: "rust", label: "Rust" },
  { value: "cpp", label: "C++" },
  { value: "csharp", label: "C#" },
  { value: "ruby", label: "Ruby" },
  { value: "php", label: "PHP" },
  { value: "sql", label: "SQL" },
  { value: "html", label: "HTML/CSS" },
];

const EXAMPLE_PROMPTS = [
  "Create a REST API with Express.js and JWT authentication",
  "Build a React hook for debounced search",
  "Write a Python script to parse CSV and generate reports",
  "Create a PostgreSQL migration for a user roles system",
];

export default function CodeGeneratorPage() {
  const [prompt, setPrompt] = useState("");
  const [language, setLanguage] = useState("any");
  const [loading, setLoading] = useState(false);
  const [conversationId, setConversationId] = useState(null);
  const [messages, setMessages] = useState([]);
  const [followUp, setFollowUp] = useState("");
  const scrollRef = useRef(null);

  useEffect(() => {
    settingsAPI.get().then(res => {
      if (res.data.default_language) setLanguage(res.data.default_language);
    }).catch(() => {});
  }, []);

  useEffect(() => {
    if (scrollRef.current) {
      scrollRef.current.scrollTop = scrollRef.current.scrollHeight;
    }
  }, [messages]);

  const handleGenerate = async () => {
    if (!prompt.trim()) {
      toast.error("Please enter a prompt");
      return;
    }
    setLoading(true);
    try {
      const res = await conversationAPI.create({
        type: "generate",
        prompt: prompt.trim(),
        language,
      });
      setConversationId(res.data.id);
      setMessages(res.data.messages);
      toast.success("Code generated successfully");
    } catch (err) {
      toast.error(err.response?.data?.detail || "Generation failed");
    } finally {
      setLoading(false);
    }
  };

  const handleFollowUp = async () => {
    if (!followUp.trim() || !conversationId) return;
    const msg = followUp.trim();
    setFollowUp("");
    setMessages(prev => [...prev, { role: "user", content: msg, created_at: new Date().toISOString() }]);
    setLoading(true);
    try {
      const res = await conversationAPI.sendMessage(conversationId, { content: msg });
      setMessages(prev => [...prev, res.data.assistant_message]);
    } catch (err) {
      toast.error(err.response?.data?.detail || "Failed to send follow-up");
      setMessages(prev => prev.slice(0, -1));
    } finally {
      setLoading(false);
    }
  };

  const handleNewSession = () => {
    setConversationId(null);
    setMessages([]);
    setPrompt("");
    setFollowUp("");
  };

  const handleExportMarkdown = () => {
    const content = messages
      .map(m => `## ${m.role === "user" ? "Prompt" : "Response"}\n\n${m.content}`)
      .join("\n\n---\n\n");
    const blob = new Blob([content], { type: "text/markdown" });
    const url = URL.createObjectURL(blob);
    const a = document.createElement("a");
    a.href = url;
    a.download = "code-generation.md";
    document.body.appendChild(a);
    a.click();
    document.body.removeChild(a);
    URL.revokeObjectURL(url);
  };

  const hasConversation = messages.length > 0;

  return (
    <div className="h-full flex flex-col" data-testid="code-generator-page">
      {/* Header */}
      <div className="px-6 md:px-8 py-5 border-b border-zinc-800/80">
        <div className="flex items-center justify-between">
          <div className="flex items-center gap-3">
            <div className="w-9 h-9 rounded-lg bg-[#00FF94]/10 flex items-center justify-center">
              <Code2 className="w-4.5 h-4.5 text-[#00FF94]" />
            </div>
            <div>
              <h1 className="text-xl font-bold text-white" style={{ fontFamily: "'Space Grotesk', sans-serif" }}>Code Generator</h1>
              <p className="text-sm text-zinc-500">Describe what you need, get production-ready code</p>
            </div>
          </div>
          <div className="flex items-center gap-2">
            {hasConversation && (
              <>
                <Button
                  variant="outline"
                  size="sm"
                  onClick={handleExportMarkdown}
                  className="border-zinc-800 text-zinc-400 hover:text-white h-8"
                  data-testid="export-markdown-button"
                >
                  <Download className="w-3.5 h-3.5 mr-1.5" /> Export
                </Button>
                <Button
                  variant="outline"
                  size="sm"
                  onClick={handleNewSession}
                  className="border-zinc-800 text-zinc-400 hover:text-[#00FF94] hover:border-[#00FF94]/30 h-8"
                  data-testid="new-session-button"
                >
                  <Plus className="w-3.5 h-3.5 mr-1.5" /> New Session
                </Button>
              </>
            )}
          </div>
        </div>
      </div>

      {/* Content */}
      <div className="flex-1 flex flex-col lg:flex-row overflow-hidden">
        {/* Input Panel */}
        <div className={`lg:w-[38%] border-b lg:border-b-0 lg:border-r border-zinc-800/80 flex flex-col ${hasConversation ? "hidden lg:flex" : ""}`}>
          <div className="flex-1 p-6 md:p-8 flex flex-col">
            <div className="flex items-center justify-between mb-4">
              <label className="text-sm font-medium text-zinc-300">Prompt</label>
              <Select value={language} onValueChange={setLanguage}>
                <SelectTrigger className="w-40 h-8 bg-zinc-900 border-zinc-800 text-sm text-zinc-300" data-testid="language-select">
                  <SelectValue />
                </SelectTrigger>
                <SelectContent className="bg-zinc-900 border-zinc-800">
                  {LANGUAGES.map((l) => (
                    <SelectItem key={l.value} value={l.value} className="text-zinc-300 focus:bg-zinc-800 focus:text-white">
                      {l.label}
                    </SelectItem>
                  ))}
                </SelectContent>
              </Select>
            </div>

            <Textarea
              value={prompt}
              onChange={(e) => setPrompt(e.target.value)}
              placeholder="Describe the code you want to generate..."
              className="flex-1 min-h-[160px] bg-zinc-900/50 border-zinc-800 text-white placeholder:text-zinc-600 resize-none focus:border-[#00FF94]/30 font-mono text-sm"
              data-testid="code-prompt-input"
              onKeyDown={(e) => {
                if (e.key === "Enter" && (e.metaKey || e.ctrlKey)) handleGenerate();
              }}
            />

            {!prompt && (
              <div className="mt-4 space-y-2">
                <p className="text-xs text-zinc-600 uppercase tracking-wider font-medium">Try an example</p>
                <div className="flex flex-wrap gap-2">
                  {EXAMPLE_PROMPTS.map((ex, i) => (
                    <button
                      key={i}
                      onClick={() => setPrompt(ex)}
                      className="text-xs px-3 py-1.5 rounded-md bg-zinc-900 border border-zinc-800 text-zinc-400 hover:text-[#00FF94] hover:border-[#00FF94]/20 transition-all"
                      data-testid={`example-prompt-${i}`}
                    >
                      {ex.length > 40 ? ex.slice(0, 40) + "..." : ex}
                    </button>
                  ))}
                </div>
              </div>
            )}

            <div className="flex items-center gap-3 mt-5">
              <Button
                onClick={handleGenerate}
                disabled={loading || !prompt.trim()}
                className="flex-1 bg-[#00FF94] text-black hover:bg-[#00FF94]/90 font-semibold shadow-[0_0_15px_rgba(0,255,148,0.2)] hover:shadow-[0_0_25px_rgba(0,255,148,0.35)] disabled:opacity-40 disabled:shadow-none transition-all"
                data-testid="generate-code-button"
              >
                {loading && !hasConversation ? (
                  <><Loader2 className="w-4 h-4 animate-spin mr-2" /> Generating...</>
                ) : (
                  <><Sparkles className="w-4 h-4 mr-2" /> Generate Code</>
                )}
              </Button>
              {prompt && (
                <Button variant="outline" onClick={() => setPrompt("")} className="border-zinc-800 text-zinc-400 hover:text-white" data-testid="clear-button">
                  <Trash2 className="w-4 h-4" />
                </Button>
              )}
            </div>

            <p className="text-xs text-zinc-600 mt-3">
              <kbd className="px-1.5 py-0.5 rounded bg-zinc-900 border border-zinc-800 text-zinc-500 font-mono text-[10px]">Ctrl</kbd>
              {" + "}
              <kbd className="px-1.5 py-0.5 rounded bg-zinc-900 border border-zinc-800 text-zinc-500 font-mono text-[10px]">Enter</kbd>
              {" to generate"}
            </p>
          </div>
        </div>

        {/* Output Panel - Conversation Thread */}
        <div className="flex-1 flex flex-col overflow-hidden">
          {hasConversation ? (
            <>
              <div className="flex-1 overflow-auto p-6 md:p-8" ref={scrollRef}>
                <div className="space-y-6">
                  {messages.map((msg, i) => (
                    <div key={i} className="animate-fade-in" data-testid={`message-${i}`}>
                      <div className="flex items-center gap-2 mb-2">
                        <div className={`w-6 h-6 rounded-md flex items-center justify-center ${
                          msg.role === "user" ? "bg-zinc-800" : "bg-[#00FF94]/10"
                        }`}>
                          {msg.role === "user" ? (
                            <User className="w-3.5 h-3.5 text-zinc-400" />
                          ) : (
                            <Bot className="w-3.5 h-3.5 text-[#00FF94]" />
                          )}
                        </div>
                        <span className="text-xs text-zinc-500 font-medium">
                          {msg.role === "user" ? "You" : "CodeFixAI"}
                        </span>
                      </div>
                      {msg.role === "user" ? (
                        <div className="pl-8">
                          <p className="text-sm text-zinc-300 font-mono bg-zinc-900/50 rounded-lg px-4 py-3 border border-zinc-800/50">
                            {msg.content}
                          </p>
                        </div>
                      ) : (
                        <div className="pl-8">
                          <MarkdownRenderer content={msg.content} />
                        </div>
                      )}
                    </div>
                  ))}
                  {loading && (
                    <div className="flex items-center gap-2 pl-8" data-testid="loading-indicator">
                      <div className="w-6 h-6 rounded-md bg-[#00FF94]/10 flex items-center justify-center">
                        <Bot className="w-3.5 h-3.5 text-[#00FF94]" />
                      </div>
                      <div className="flex items-center gap-1.5">
                        <span className="w-1.5 h-1.5 rounded-full bg-[#00FF94] animate-blink" />
                        <span className="w-1.5 h-1.5 rounded-full bg-[#00FF94] animate-blink" style={{ animationDelay: "0.2s" }} />
                        <span className="w-1.5 h-1.5 rounded-full bg-[#00FF94] animate-blink" style={{ animationDelay: "0.4s" }} />
                      </div>
                      <span className="text-xs text-zinc-500">Thinking...</span>
                    </div>
                  )}
                </div>
              </div>

              {/* Follow-up Input */}
              <div className="border-t border-zinc-800/80 p-4">
                <div className="flex items-center gap-3">
                  <Input
                    value={followUp}
                    onChange={(e) => setFollowUp(e.target.value)}
                    placeholder="Ask a follow-up... e.g. 'Add error handling' or 'Convert to TypeScript'"
                    className="flex-1 bg-zinc-900/50 border-zinc-800 text-white placeholder:text-zinc-600 focus:border-[#00FF94]/30 h-10 font-mono text-sm"
                    data-testid="follow-up-input"
                    onKeyDown={(e) => {
                      if (e.key === "Enter" && !e.shiftKey) {
                        e.preventDefault();
                        handleFollowUp();
                      }
                    }}
                    disabled={loading}
                  />
                  <Button
                    onClick={handleFollowUp}
                    disabled={loading || !followUp.trim()}
                    className="bg-[#00FF94] text-black hover:bg-[#00FF94]/90 h-10 px-4 disabled:opacity-40"
                    data-testid="send-follow-up-button"
                  >
                    {loading ? <Loader2 className="w-4 h-4 animate-spin" /> : <Send className="w-4 h-4" />}
                  </Button>
                </div>
                <p className="text-xs text-zinc-600 mt-2">
                  Refine your code with follow-up prompts. The AI remembers the full conversation.
                </p>
              </div>
            </>
          ) : loading ? (
            <div className="flex-1 flex flex-col items-center justify-center text-center" data-testid="loading-indicator">
              <div className="w-12 h-12 rounded-xl bg-[#00FF94]/10 flex items-center justify-center mb-4 animate-pulse-glow">
                <Sparkles className="w-6 h-6 text-[#00FF94]" />
              </div>
              <p className="text-zinc-400 text-sm">Generating code...</p>
              <div className="flex items-center gap-1 mt-2">
                <span className="w-1.5 h-1.5 rounded-full bg-[#00FF94] animate-blink" />
                <span className="w-1.5 h-1.5 rounded-full bg-[#00FF94] animate-blink" style={{ animationDelay: "0.2s" }} />
                <span className="w-1.5 h-1.5 rounded-full bg-[#00FF94] animate-blink" style={{ animationDelay: "0.4s" }} />
              </div>
            </div>
          ) : (
            <div className="flex-1 flex flex-col items-center justify-center text-center p-8" data-testid="empty-state">
              <div className="w-16 h-16 rounded-2xl bg-zinc-900 border border-zinc-800 flex items-center justify-center mb-5">
                <Code2 className="w-8 h-8 text-zinc-700" />
              </div>
              <h3 className="text-lg font-semibold text-zinc-400 mb-2" style={{ fontFamily: "'Space Grotesk', sans-serif" }}>No code generated yet</h3>
              <p className="text-sm text-zinc-600 max-w-sm">
                Write a prompt on the left and click Generate Code to get started. You can refine with follow-up messages.
              </p>
            </div>
          )}
        </div>
      </div>
    </div>
  );
}
