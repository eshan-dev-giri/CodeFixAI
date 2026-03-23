import { useState, useEffect, useCallback } from "react";
import { historyAPI } from "@/services/api";
import { Button } from "@/components/ui/button";
import { Card, CardContent } from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";
import { Tabs, TabsList, TabsTrigger } from "@/components/ui/tabs";
import { ScrollArea } from "@/components/ui/scroll-area";
import {
  DropdownMenu,
  DropdownMenuContent,
  DropdownMenuItem,
  DropdownMenuTrigger,
} from "@/components/ui/dropdown-menu";
import MarkdownRenderer from "@/components/MarkdownRenderer";
import { History, Code2, Bug, Trash2, MoreVertical, X, Clock, Loader2 } from "lucide-react";
import { toast } from "sonner";

export default function HistoryPage() {
  const [items, setItems] = useState([]);
  const [loading, setLoading] = useState(true);
  const [filter, setFilter] = useState("all");
  const [selected, setSelected] = useState(null);

  const fetchHistory = useCallback(async () => {
    setLoading(true);
    try {
      const params = {};
      if (filter !== "all") params.type = filter;
      const res = await historyAPI.getAll(params);
      setItems(res.data.items || []);
    } catch (err) {
      toast.error("Failed to load history");
    } finally {
      setLoading(false);
    }
  }, [filter]);

  useEffect(() => {
    fetchHistory();
  }, [fetchHistory]);

  const handleDelete = async (id) => {
    try {
      await historyAPI.deleteItem(id);
      setItems((prev) => prev.filter((item) => item.id !== id));
      if (selected?.id === id) setSelected(null);
      toast.success("Item deleted");
    } catch {
      toast.error("Failed to delete");
    }
  };

  const handleClearAll = async () => {
    try {
      await historyAPI.clearAll();
      setItems([]);
      setSelected(null);
      toast.success("History cleared");
    } catch {
      toast.error("Failed to clear history");
    }
  };

  const formatDate = (dateStr) => {
    const d = new Date(dateStr);
    const now = new Date();
    const diff = now - d;
    if (diff < 60000) return "Just now";
    if (diff < 3600000) return `${Math.floor(diff / 60000)}m ago`;
    if (diff < 86400000) return `${Math.floor(diff / 3600000)}h ago`;
    return d.toLocaleDateString("en-US", { month: "short", day: "numeric" });
  };

  return (
    <div className="h-full flex flex-col" data-testid="history-page">
      {/* Header */}
      <div className="px-6 md:px-8 py-5 border-b border-zinc-800/80">
        <div className="flex items-center justify-between">
          <div className="flex items-center gap-3">
            <div className="w-9 h-9 rounded-lg bg-zinc-800 flex items-center justify-center">
              <History className="w-4.5 h-4.5 text-zinc-400" />
            </div>
            <div>
              <h1 className="text-xl font-bold text-white" style={{ fontFamily: "'Space Grotesk', sans-serif" }}>History</h1>
              <p className="text-sm text-zinc-500">{items.length} saved sessions</p>
            </div>
          </div>
          <div className="flex items-center gap-3">
            <Tabs value={filter} onValueChange={setFilter}>
              <TabsList className="bg-zinc-900 border border-zinc-800 h-8">
                <TabsTrigger value="all" className="text-xs h-6 data-[state=active]:bg-zinc-800 data-[state=active]:text-white" data-testid="filter-all">All</TabsTrigger>
                <TabsTrigger value="generate" className="text-xs h-6 data-[state=active]:bg-zinc-800 data-[state=active]:text-white" data-testid="filter-generate">Generated</TabsTrigger>
                <TabsTrigger value="debug" className="text-xs h-6 data-[state=active]:bg-zinc-800 data-[state=active]:text-white" data-testid="filter-debug">Debugged</TabsTrigger>
              </TabsList>
            </Tabs>
            {items.length > 0 && (
              <Button
                variant="outline"
                size="sm"
                onClick={handleClearAll}
                className="border-zinc-800 text-zinc-400 hover:text-red-400 hover:border-red-400/30 h-8"
                data-testid="clear-all-history-button"
              >
                <Trash2 className="w-3.5 h-3.5 mr-1.5" />
                Clear
              </Button>
            )}
          </div>
        </div>
      </div>

      {/* Content */}
      <div className="flex-1 flex overflow-hidden">
        {/* List */}
        <div className={`${selected ? "hidden lg:flex" : "flex"} flex-col w-full lg:w-[380px] border-r border-zinc-800/80`}>
          <ScrollArea className="flex-1">
            <div className="p-3 space-y-1.5">
              {loading ? (
                <div className="flex items-center justify-center py-20" data-testid="history-loading">
                  <Loader2 className="w-5 h-5 animate-spin text-zinc-500" />
                </div>
              ) : items.length === 0 ? (
                <div className="flex flex-col items-center justify-center py-20 text-center px-6" data-testid="history-empty">
                  <div className="w-14 h-14 rounded-2xl bg-zinc-900 border border-zinc-800 flex items-center justify-center mb-4">
                    <History className="w-7 h-7 text-zinc-700" />
                  </div>
                  <p className="text-sm text-zinc-500">No history yet</p>
                  <p className="text-xs text-zinc-600 mt-1">Generate code or debug errors to see them here</p>
                </div>
              ) : (
                items.map((item) => (
                  <button
                    key={item.id}
                    onClick={() => setSelected(item)}
                    className={`w-full text-left p-3 rounded-lg transition-all duration-150 group ${
                      selected?.id === item.id
                        ? "bg-zinc-800/80 border border-zinc-700"
                        : "hover:bg-zinc-900/80 border border-transparent"
                    }`}
                    data-testid={`history-item-${item.id}`}
                  >
                    <div className="flex items-start justify-between gap-2">
                      <div className="flex items-center gap-2 min-w-0">
                        {item.type === "generate" ? (
                          <Code2 className="w-3.5 h-3.5 text-[#00FF94] shrink-0" />
                        ) : (
                          <Bug className="w-3.5 h-3.5 text-[#007AFF] shrink-0" />
                        )}
                        <Badge
                          variant="outline"
                          className={`text-[10px] px-1.5 py-0 ${
                            item.type === "generate"
                              ? "border-[#00FF94]/20 text-[#00FF94]"
                              : "border-[#007AFF]/20 text-[#007AFF]"
                          }`}
                        >
                          {item.type === "generate" ? "gen" : "debug"}
                        </Badge>
                      </div>
                      <DropdownMenu>
                        <DropdownMenuTrigger asChild>
                          <button
                            className="opacity-0 group-hover:opacity-100 p-1 rounded hover:bg-zinc-800 transition-all"
                            onClick={(e) => e.stopPropagation()}
                            data-testid={`history-item-menu-${item.id}`}
                          >
                            <MoreVertical className="w-3.5 h-3.5 text-zinc-500" />
                          </button>
                        </DropdownMenuTrigger>
                        <DropdownMenuContent align="end" className="bg-zinc-900 border-zinc-800 min-w-[120px]">
                          <DropdownMenuItem
                            onClick={(e) => { e.stopPropagation(); handleDelete(item.id); }}
                            className="text-red-400 focus:text-red-400 focus:bg-red-400/10 cursor-pointer text-xs"
                          >
                            <Trash2 className="w-3.5 h-3.5 mr-2" /> Delete
                          </DropdownMenuItem>
                        </DropdownMenuContent>
                      </DropdownMenu>
                    </div>
                    <p className="text-sm text-zinc-300 mt-2 line-clamp-2 leading-relaxed">{item.prompt}</p>
                    <div className="flex items-center gap-1.5 mt-2 text-xs text-zinc-600">
                      <Clock className="w-3 h-3" />
                      {formatDate(item.created_at)}
                    </div>
                  </button>
                ))
              )}
            </div>
          </ScrollArea>
        </div>

        {/* Detail Panel */}
        <div className={`${selected ? "flex" : "hidden lg:flex"} flex-1 flex-col overflow-hidden`}>
          {selected ? (
            <>
              <div className="flex items-center justify-between px-6 py-3 border-b border-zinc-800/80">
                <div className="flex items-center gap-2">
                  <Badge
                    className={
                      selected.type === "generate"
                        ? "bg-[#00FF94]/10 text-[#00FF94] border-[#00FF94]/20"
                        : "bg-[#007AFF]/10 text-[#007AFF] border-[#007AFF]/20"
                    }
                    variant="outline"
                  >
                    {selected.type === "generate" ? "Code Generation" : "Error Debug"}
                  </Badge>
                  <span className="text-xs text-zinc-600">{formatDate(selected.created_at)}</span>
                </div>
                <Button
                  variant="ghost"
                  size="icon"
                  onClick={() => setSelected(null)}
                  className="lg:hidden h-8 w-8 text-zinc-400"
                  data-testid="close-detail-button"
                >
                  <X className="w-4 h-4" />
                </Button>
              </div>
              <div className="px-6 py-4 border-b border-zinc-800/50 bg-zinc-900/30">
                <p className="text-xs text-zinc-500 uppercase tracking-wider mb-1.5 font-medium">Prompt</p>
                <p className="text-sm text-zinc-300 font-mono leading-relaxed">{selected.prompt}</p>
              </div>
              <ScrollArea className="flex-1">
                <div className="p-6">
                  <MarkdownRenderer content={selected.response} />
                </div>
              </ScrollArea>
            </>
          ) : (
            <div className="flex-1 flex items-center justify-center" data-testid="history-detail-empty">
              <div className="text-center">
                <div className="w-14 h-14 rounded-2xl bg-zinc-900 border border-zinc-800 flex items-center justify-center mx-auto mb-4">
                  <History className="w-7 h-7 text-zinc-700" />
                </div>
                <p className="text-sm text-zinc-500">Select an item to view details</p>
              </div>
            </div>
          )}
        </div>
      </div>
    </div>
  );
}
