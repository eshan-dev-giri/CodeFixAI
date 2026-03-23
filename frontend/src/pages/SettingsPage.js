import { useState, useEffect } from "react";
import { settingsAPI } from "@/services/api";
import { useAuth } from "@/context/AuthContext";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Label } from "@/components/ui/label";
import { Card, CardContent, CardHeader, CardTitle, CardDescription } from "@/components/ui/card";
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from "@/components/ui/select";
import { Separator } from "@/components/ui/separator";
import { Settings, Save, Loader2, User, Code2, Type } from "lucide-react";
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

const FONT_SIZES = [
  { value: 12, label: "12px - Small" },
  { value: 13, label: "13px - Compact" },
  { value: 14, label: "14px - Default" },
  { value: 15, label: "15px - Medium" },
  { value: 16, label: "16px - Large" },
  { value: 18, label: "18px - Extra Large" },
];

export default function SettingsPage() {
  const { user } = useAuth();
  const [loading, setLoading] = useState(true);
  const [saving, setSaving] = useState(false);
  const [settings, setSettings] = useState({
    name: "",
    default_language: "any",
    editor_font_size: 14,
  });

  useEffect(() => {
    loadSettings();
  }, []);

  const loadSettings = async () => {
    try {
      const res = await settingsAPI.get();
      setSettings({
        name: res.data.name || user?.name || "",
        default_language: res.data.default_language || "any",
        editor_font_size: res.data.editor_font_size || 14,
      });
    } catch {
      setSettings(prev => ({ ...prev, name: user?.name || "" }));
    } finally {
      setLoading(false);
    }
  };

  const handleSave = async () => {
    setSaving(true);
    try {
      await settingsAPI.update(settings);
      toast.success("Settings saved successfully");
    } catch (err) {
      toast.error(err.response?.data?.detail || "Failed to save settings");
    } finally {
      setSaving(false);
    }
  };

  if (loading) {
    return (
      <div className="flex items-center justify-center h-full">
        <Loader2 className="w-6 h-6 animate-spin text-zinc-500" />
      </div>
    );
  }

  return (
    <div className="h-full flex flex-col" data-testid="settings-page">
      {/* Header */}
      <div className="px-6 md:px-8 py-5 border-b border-zinc-800/80">
        <div className="flex items-center justify-between">
          <div className="flex items-center gap-3">
            <div className="w-9 h-9 rounded-lg bg-zinc-800 flex items-center justify-center">
              <Settings className="w-4.5 h-4.5 text-zinc-400" />
            </div>
            <div>
              <h1 className="text-xl font-bold text-white" style={{ fontFamily: "'Space Grotesk', sans-serif" }}>Settings</h1>
              <p className="text-sm text-zinc-500">Manage your preferences</p>
            </div>
          </div>
          <Button
            onClick={handleSave}
            disabled={saving}
            className="bg-[#00FF94] text-black hover:bg-[#00FF94]/90 font-semibold shadow-[0_0_15px_rgba(0,255,148,0.2)] hover:shadow-[0_0_25px_rgba(0,255,148,0.35)]"
            data-testid="save-settings-button"
          >
            {saving ? <Loader2 className="w-4 h-4 animate-spin mr-2" /> : <Save className="w-4 h-4 mr-2" />}
            Save Changes
          </Button>
        </div>
      </div>

      {/* Content */}
      <div className="flex-1 overflow-auto p-6 md:p-8">
        <div className="max-w-2xl space-y-6">
          {/* Profile Section */}
          <Card className="border-zinc-800 bg-zinc-900/50">
            <CardHeader>
              <div className="flex items-center gap-2">
                <User className="w-4 h-4 text-[#00FF94]" />
                <CardTitle className="text-base text-white" style={{ fontFamily: "'Space Grotesk', sans-serif" }}>Profile</CardTitle>
              </div>
              <CardDescription className="text-zinc-500">Your personal information</CardDescription>
            </CardHeader>
            <CardContent className="space-y-4">
              <div className="space-y-2">
                <Label className="text-zinc-400">Display Name</Label>
                <Input
                  value={settings.name}
                  onChange={(e) => setSettings({ ...settings, name: e.target.value })}
                  placeholder="Your name"
                  className="bg-zinc-900 border-zinc-800 text-white placeholder:text-zinc-600 focus:border-[#00FF94]/40"
                  data-testid="settings-name-input"
                />
              </div>
              <div className="space-y-2">
                <Label className="text-zinc-400">Email</Label>
                <Input
                  value={user?.email || ""}
                  disabled
                  className="bg-zinc-900/50 border-zinc-800 text-zinc-500 cursor-not-allowed"
                  data-testid="settings-email-input"
                />
                <p className="text-xs text-zinc-600">Email cannot be changed</p>
              </div>
            </CardContent>
          </Card>

          {/* Code Preferences */}
          <Card className="border-zinc-800 bg-zinc-900/50">
            <CardHeader>
              <div className="flex items-center gap-2">
                <Code2 className="w-4 h-4 text-[#00FF94]" />
                <CardTitle className="text-base text-white" style={{ fontFamily: "'Space Grotesk', sans-serif" }}>Code Preferences</CardTitle>
              </div>
              <CardDescription className="text-zinc-500">Default settings for code generation</CardDescription>
            </CardHeader>
            <CardContent className="space-y-4">
              <div className="space-y-2">
                <Label className="text-zinc-400">Default Language</Label>
                <Select
                  value={settings.default_language}
                  onValueChange={(val) => setSettings({ ...settings, default_language: val })}
                >
                  <SelectTrigger className="bg-zinc-900 border-zinc-800 text-zinc-300" data-testid="settings-language-select">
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
                <p className="text-xs text-zinc-600">This will be pre-selected when you open the Code Generator</p>
              </div>

              <Separator className="bg-zinc-800" />

              <div className="space-y-2">
                <Label className="text-zinc-400">Editor Font Size</Label>
                <Select
                  value={String(settings.editor_font_size)}
                  onValueChange={(val) => setSettings({ ...settings, editor_font_size: parseInt(val) })}
                >
                  <SelectTrigger className="bg-zinc-900 border-zinc-800 text-zinc-300" data-testid="settings-font-size-select">
                    <SelectValue />
                  </SelectTrigger>
                  <SelectContent className="bg-zinc-900 border-zinc-800">
                    {FONT_SIZES.map((f) => (
                      <SelectItem key={f.value} value={String(f.value)} className="text-zinc-300 focus:bg-zinc-800 focus:text-white">
                        {f.label}
                      </SelectItem>
                    ))}
                  </SelectContent>
                </Select>
                <p className="text-xs text-zinc-600">Font size for code display in generated results</p>
              </div>
            </CardContent>
          </Card>

          {/* About Section */}
          <Card className="border-zinc-800 bg-zinc-900/50">
            <CardContent className="pt-6">
              <div className="flex items-center justify-between">
                <div>
                  <p className="text-sm text-zinc-300 font-medium">CodeFixAI</p>
                  <p className="text-xs text-zinc-600 mt-0.5">Powered by GPT-5.2 via Emergent LLM</p>
                </div>
                <div className="text-right">
                  <p className="text-xs text-zinc-500">Version 1.0.0</p>
                </div>
              </div>
            </CardContent>
          </Card>
        </div>
      </div>
    </div>
  );
}
