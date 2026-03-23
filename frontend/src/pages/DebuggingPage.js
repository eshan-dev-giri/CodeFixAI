import { useState, useRef, useEffect } from "react";
import { conversationAPI } from "@/services/api";
import { Textarea } from "@/components/ui/textarea";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { ScrollArea } from "@/components/ui/scroll-area";
import MarkdownRenderer from "@/components/MarkdownRenderer";
import { Bug, Search, Loader2, Trash2, Plus, Send, Download, User, Bot } from "lucide-react";
import { toast } from "sonner";

const EXAMPLE_ERRORS = [
  "TypeError: Cannot read properties of undefined (reading 'map')",
  "ModuleNotFoundError: No module named 'pandas'",
  "CORS policy: No 'Access-Control-Allow-Origin' header is present",
  "ORA-00942: table or view does not exist",
];

export default function DebuggingPage() {
  const [errorMsg, setErrorMsg] = useState("");
  const [codeContext, setCodeContext] = useState("");
  const [loading, setLoading] = useState(false);
  const [showContext, setShowContext] = useState(false);
  const [conversationId, setConversationId] = useState(null);
  const [messages, setMessages] = useState([]);
  const [followUp, setFollowUp] = useState("");
  const scrollRef = useRef(null);

  useEffect(() => {
    if (scrollRef.current) {
      scrollRef.current.scrollTop = scrollRef.current.scrollHeight;
    }
  }, [messages]);

  const handleAnalyze = async () => {
    if (!errorMsg.trim()) {
      toast.error("Please paste an error message");
      return;
    }
    setLoading(true);
    try {
      const res = await conversationAPI.create({
        type: "debug",
        prompt: errorMsg.trim(),
        code_context: codeContext.trim(),
      });
      setConversationId(res.data.id);
      setMessages(res.data.messages);
      toast.success("Error analyzed successfully");
    } catch (err) {
      toast.error(err.response?.data?.detail || "Analysis failed");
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
    setErrorMsg("");
    setCodeContext("");
    setFollowUp("");
    setShowContext(false);
  };

  const handleExportMarkdown = () => {
    const content = messages
      .map(m => `## ${m.role === "user" ? "Error/Question" : "Analysis"}\n\n${m.content}`)
      .join("\n\n---\n\n");
    const blob = new Blob([content], { type: "text/markdown" });
    const url = URL.createObjectURL(blob);
    const a = document.createElement("a");
    a.href = url;
    a.download = "debug-analysis.md";
    document.body.appendChild(a);
    a.click();
    document.body.removeChild(a);
    URL.revokeObjectURL(url);
  };

  const hasConversation = messages.length > 0;

  return (
    <div className="h-full flex flex-col" data-testid="debugging-page">
      {/* Header */}
      <div className="px-6 md:px-8 py-5 border-b border-zinc-800/80">
        <div className="flex items-center justify-between">
          <div className="flex items-center gap-3">
            <div className="w-9 h-9 rounded-lg bg-[#007AFF]/10 flex items-center justify-center">
              <Bug className="w-4.5 h-4.5 text-[#007AFF]" />
            </div>
            <div>
              <h1 className="text-xl font-bold text-white" style={{ fontFamily: "'Space Grotesk', sans-serif" }}>Debugging Assistant</h1>
              <p className="text-sm text-zinc-500">Paste an error, get an instant diagnosis and fix</p>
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
                  data-testid="export-debug-button"
                >
                  <Download className="w-3.5 h-3.5 mr-1.5" /> Export
                </Button>
                <Button
                  variant="outline"
                  size="sm"
                  onClick={handleNewSession}
                  className="border-zinc-800 text-zinc-400 hover:text-[#007AFF] hover:border-[#007AFF]/30 h-8"
                  data-testid="new-debug-session-button"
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
            <label className="text-sm font-medium text-zinc-300 mb-3">Error Message</label>
            <Textarea
              value={errorMsg}
              onChange={(e) => setErrorMsg(e.target.value)}
              placeholder="Paste your error message or stack trace here..."
              className="flex-1 min-h-[120px] bg-zinc-900/50 border-zinc-800 text-red-400 placeholder:text-zinc-600 resize-none focus:border-[#007AFF]/30 font-mono text-sm"
              data-testid="error-message-input"
              onKeyDown={(e) => {
                if (e.key === "Enter" && (e.metaKey || e.ctrlKey)) handleAnalyze();
              }}
            />

            <button
              onClick={() => setShowContext(!showContext)}
              className="text-xs text-zinc-500 hover:text-zinc-300 mt-3 text-left transition-colors"
              data-testid="toggle-context-button"
            >
              {showContext ? "- Hide code context" : "+ Add code context (optional)"}
            </button>

            {showContext && (
              <Textarea
                value={codeContext}
                onChange={(e) => setCodeContext(e.target.value)}
                placeholder="Paste the relevant code that's causing the error..."
                className="mt-2 min-h-[100px] bg-zinc-900/50 border-zinc-800 text-white placeholder:text-zinc-600 resize-none focus:border-[#007AFF]/30 font-mono text-sm"
                data-testid="code-context-input"
              />
            )}

            {!errorMsg && (
              <div className="mt-4 space-y-2">
                <p className="text-xs text-zinc-600 uppercase tracking-wider font-medium">Common errors</p>
                <div className="space-y-1.5">
                  {EXAMPLE_ERRORS.map((ex, i) => (
                    <button
                      key={i}
                      onClick={() => setErrorMsg(ex)}
                      className="w-full text-left text-xs px-3 py-2 rounded-md bg-zinc-900 border border-zinc-800 text-red-400/70 hover:text-red-400 hover:border-red-400/20 transition-all font-mono truncate"
                      data-testid={`example-error-${i}`}
                    >
                      {ex}
                    </button>
                  ))}
                </div>
              </div>
            )}

            <div className="flex items-center gap-3 mt-5">
              <Button
                onClick={handleAnalyze}
                disabled={loading || !errorMsg.trim()}
                className="flex-1 bg-[#007AFF] text-white hover:bg-[#007AFF]/90 font-semibold shadow-[0_0_15px_rgba(0,122,255,0.2)] hover:shadow-[0_0_25px_rgba(0,122,255,0.35)] disabled:opacity-40 disabled:shadow-none transition-all"
                data-testid="analyze-error-button"
              >
                {loading && !hasConversation ? (
                  <><Loader2 className="w-4 h-4 animate-spin mr-2" /> Analyzing...</>
                ) : (
                  <><Search className="w-4 h-4 mr-2" /> Analyze Error</>
                )}
              </Button>
              {errorMsg && (
                <Button variant="outline" onClick={() => { setErrorMsg(""); setCodeContext(""); }} className="border-zinc-800 text-zinc-400 hover:text-white" data-testid="debug-clear-button">
                  <Trash2 className="w-4 h-4" />
                </Button>
              )}
            </div>

            <p className="text-xs text-zinc-600 mt-3">
              <kbd className="px-1.5 py-0.5 rounded bg-zinc-900 border border-zinc-800 text-zinc-500 font-mono text-[10px]">Ctrl</kbd>
              {" + "}
              <kbd className="px-1.5 py-0.5 rounded bg-zinc-900 border border-zinc-800 text-zinc-500 font-mono text-[10px]">Enter</kbd>
              {" to analyze"}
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
                    <div key={i} className="animate-fade-in" data-testid={`debug-message-${i}`}>
                      <div className="flex items-center gap-2 mb-2">
                        <div className={`w-6 h-6 rounded-md flex items-center justify-center ${
                          msg.role === "user" ? "bg-zinc-800" : "bg-[#007AFF]/10"
                        }`}>
                          {msg.role === "user" ? (
                            <User className="w-3.5 h-3.5 text-zinc-400" />
                          ) : (
                            <Bot className="w-3.5 h-3.5 text-[#007AFF]" />
                          )}
                        </div>
                        <span className="text-xs text-zinc-500 font-medium">
                          {msg.role === "user" ? "You" : "CodeFixAI"}
                        </span>
                      </div>
                      {msg.role === "user" ? (
                        <div className="pl-8">
                          <p className="text-sm text-red-400/80 font-mono bg-zinc-900/50 rounded-lg px-4 py-3 border border-zinc-800/50 whitespace-pre-wrap">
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
                    <div className="flex items-center gap-2 pl-8" data-testid="debug-loading-indicator">
                      <div className="w-6 h-6 rounded-md bg-[#007AFF]/10 flex items-center justify-center">
                        <Bot className="w-3.5 h-3.5 text-[#007AFF]" />
                      </div>
                      <div className="flex items-center gap-1.5">
                        <span className="w-1.5 h-1.5 rounded-full bg-[#007AFF] animate-blink" />
                        <span className="w-1.5 h-1.5 rounded-full bg-[#007AFF] animate-blink" style={{ animationDelay: "0.2s" }} />
                        <span className="w-1.5 h-1.5 rounded-full bg-[#007AFF] animate-blink" style={{ animationDelay: "0.4s" }} />
                      </div>
                      <span className="text-xs text-zinc-500">Analyzing...</span>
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
                    placeholder="Ask a follow-up... e.g. 'Can you explain more?' or 'Show the fix for React'"
                    className="flex-1 bg-zinc-900/50 border-zinc-800 text-white placeholder:text-zinc-600 focus:border-[#007AFF]/30 h-10 font-mono text-sm"
                    data-testid="debug-follow-up-input"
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
                    className="bg-[#007AFF] text-white hover:bg-[#007AFF]/90 h-10 px-4 disabled:opacity-40"
                    data-testid="send-debug-follow-up-button"
                  >
                    {loading ? <Loader2 className="w-4 h-4 animate-spin" /> : <Send className="w-4 h-4" />}
                  </Button>
                </div>
                <p className="text-xs text-zinc-600 mt-2">
                  Ask follow-up questions about the error. The AI remembers the full context.
                </p>
              </div>
            </>
          ) : loading ? (
            <div className="flex-1 flex flex-col items-center justify-center text-center" data-testid="debug-loading-indicator">
              <div className="w-12 h-12 rounded-xl bg-[#007AFF]/10 flex items-center justify-center mb-4 animate-pulse">
                <Search className="w-6 h-6 text-[#007AFF]" />
              </div>
              <p className="text-zinc-400 text-sm">Analyzing error...</p>
              <div className="flex items-center gap-1 mt-2">
                <span className="w-1.5 h-1.5 rounded-full bg-[#007AFF] animate-blink" />
                <span className="w-1.5 h-1.5 rounded-full bg-[#007AFF] animate-blink" style={{ animationDelay: "0.2s" }} />
                <span className="w-1.5 h-1.5 rounded-full bg-[#007AFF] animate-blink" style={{ animationDelay: "0.4s" }} />
              </div>
            </div>
          ) : (
            <div className="flex-1 flex flex-col items-center justify-center text-center p-8" data-testid="debug-empty-state">
              <div className="w-16 h-16 rounded-2xl bg-zinc-900 border border-zinc-800 flex items-center justify-center mb-5">
                <Bug className="w-8 h-8 text-zinc-700" />
              </div>
              <h3 className="text-lg font-semibold text-zinc-400 mb-2" style={{ fontFamily: "'Space Grotesk', sans-serif" }}>No errors analyzed yet</h3>
              <p className="text-sm text-zinc-600 max-w-sm">
                Paste an error message on the left and click Analyze Error. You can refine with follow-up questions.
              </p>
            </div>
          )}
        </div>
      </div>
    </div>
  );
}
