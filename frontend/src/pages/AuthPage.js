import { useState } from "react";
import { useNavigate } from "react-router-dom";
import { useAuth } from "@/context/AuthContext";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Label } from "@/components/ui/label";
import { Card, CardContent, CardHeader, CardTitle, CardDescription } from "@/components/ui/card";
import { Tabs, TabsContent, TabsList, TabsTrigger } from "@/components/ui/tabs";
import { Terminal, ArrowRight, Loader2 } from "lucide-react";
import { toast } from "sonner";

export default function AuthPage() {
  const { login, register } = useAuth();
  const navigate = useNavigate();
  const [loading, setLoading] = useState(false);
  const [tab, setTab] = useState("login");

  const [loginForm, setLoginForm] = useState({ email: "", password: "" });
  const [regForm, setRegForm] = useState({ name: "", email: "", password: "" });

  const handleLogin = async (e) => {
    e.preventDefault();
    if (!loginForm.email || !loginForm.password) {
      toast.error("Please fill in all fields");
      return;
    }
    setLoading(true);
    try {
      await login(loginForm.email, loginForm.password);
      toast.success("Welcome back!");
      navigate("/generate");
    } catch (err) {
      toast.error(err.response?.data?.detail || "Login failed");
    } finally {
      setLoading(false);
    }
  };

  const handleRegister = async (e) => {
    e.preventDefault();
    if (!regForm.name || !regForm.email || !regForm.password) {
      toast.error("Please fill in all fields");
      return;
    }
    if (regForm.password.length < 6) {
      toast.error("Password must be at least 6 characters");
      return;
    }
    setLoading(true);
    try {
      await register(regForm.name, regForm.email, regForm.password);
      toast.success("Account created successfully!");
      navigate("/generate");
    } catch (err) {
      toast.error(err.response?.data?.detail || "Registration failed");
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="min-h-screen flex" data-testid="auth-page">
      {/* Left - Form */}
      <div className="flex-1 flex items-center justify-center p-6 md:p-12 bg-[#0A0A0A]">
        <div className="w-full max-w-md">
          <div className="flex items-center gap-2.5 mb-10">
            <div className="w-10 h-10 rounded-xl bg-[#00FF94]/10 flex items-center justify-center">
              <Terminal className="w-5 h-5 text-[#00FF94]" />
            </div>
            <span className="text-2xl font-bold tracking-tight text-white" style={{ fontFamily: "'Space Grotesk', sans-serif" }}>
              CodeFix<span className="text-[#00FF94]">AI</span>
            </span>
          </div>

          <Tabs value={tab} onValueChange={setTab} className="w-full">
            <TabsList className="w-full bg-zinc-900 border border-zinc-800 mb-6">
              <TabsTrigger value="login" className="flex-1 data-[state=active]:bg-zinc-800 data-[state=active]:text-white" data-testid="login-tab">
                Sign In
              </TabsTrigger>
              <TabsTrigger value="register" className="flex-1 data-[state=active]:bg-zinc-800 data-[state=active]:text-white" data-testid="register-tab">
                Create Account
              </TabsTrigger>
            </TabsList>

            <TabsContent value="login">
              <Card className="border-zinc-800 bg-zinc-900/50">
                <CardHeader className="pb-4">
                  <CardTitle className="text-xl text-white" style={{ fontFamily: "'Space Grotesk', sans-serif" }}>Welcome back</CardTitle>
                  <CardDescription className="text-zinc-500">Enter your credentials to continue</CardDescription>
                </CardHeader>
                <CardContent>
                  <form onSubmit={handleLogin} className="space-y-4">
                    <div className="space-y-2">
                      <Label className="text-zinc-400">Email</Label>
                      <Input
                        type="email"
                        placeholder="dev@example.com"
                        value={loginForm.email}
                        onChange={(e) => setLoginForm({ ...loginForm, email: e.target.value })}
                        className="bg-zinc-900 border-zinc-800 text-white placeholder:text-zinc-600 focus:border-[#00FF94]/40"
                        data-testid="login-email-input"
                      />
                    </div>
                    <div className="space-y-2">
                      <Label className="text-zinc-400">Password</Label>
                      <Input
                        type="password"
                        placeholder="Enter your password"
                        value={loginForm.password}
                        onChange={(e) => setLoginForm({ ...loginForm, password: e.target.value })}
                        className="bg-zinc-900 border-zinc-800 text-white placeholder:text-zinc-600 focus:border-[#00FF94]/40"
                        data-testid="login-password-input"
                      />
                    </div>
                    <Button
                      type="submit"
                      disabled={loading}
                      className="w-full bg-[#00FF94] text-black hover:bg-[#00FF94]/90 font-semibold shadow-[0_0_15px_rgba(0,255,148,0.2)] hover:shadow-[0_0_25px_rgba(0,255,148,0.35)] transition-all"
                      data-testid="login-submit-button"
                    >
                      {loading ? <Loader2 className="w-4 h-4 animate-spin" /> : <>Sign In <ArrowRight className="w-4 h-4 ml-1" /></>}
                    </Button>
                  </form>
                </CardContent>
              </Card>
            </TabsContent>

            <TabsContent value="register">
              <Card className="border-zinc-800 bg-zinc-900/50">
                <CardHeader className="pb-4">
                  <CardTitle className="text-xl text-white" style={{ fontFamily: "'Space Grotesk', sans-serif" }}>Create account</CardTitle>
                  <CardDescription className="text-zinc-500">Start generating code with AI</CardDescription>
                </CardHeader>
                <CardContent>
                  <form onSubmit={handleRegister} className="space-y-4">
                    <div className="space-y-2">
                      <Label className="text-zinc-400">Name</Label>
                      <Input
                        placeholder="Your name"
                        value={regForm.name}
                        onChange={(e) => setRegForm({ ...regForm, name: e.target.value })}
                        className="bg-zinc-900 border-zinc-800 text-white placeholder:text-zinc-600 focus:border-[#00FF94]/40"
                        data-testid="register-name-input"
                      />
                    </div>
                    <div className="space-y-2">
                      <Label className="text-zinc-400">Email</Label>
                      <Input
                        type="email"
                        placeholder="dev@example.com"
                        value={regForm.email}
                        onChange={(e) => setRegForm({ ...regForm, email: e.target.value })}
                        className="bg-zinc-900 border-zinc-800 text-white placeholder:text-zinc-600 focus:border-[#00FF94]/40"
                        data-testid="register-email-input"
                      />
                    </div>
                    <div className="space-y-2">
                      <Label className="text-zinc-400">Password</Label>
                      <Input
                        type="password"
                        placeholder="Min 6 characters"
                        value={regForm.password}
                        onChange={(e) => setRegForm({ ...regForm, password: e.target.value })}
                        className="bg-zinc-900 border-zinc-800 text-white placeholder:text-zinc-600 focus:border-[#00FF94]/40"
                        data-testid="register-password-input"
                      />
                    </div>
                    <Button
                      type="submit"
                      disabled={loading}
                      className="w-full bg-[#00FF94] text-black hover:bg-[#00FF94]/90 font-semibold shadow-[0_0_15px_rgba(0,255,148,0.2)] hover:shadow-[0_0_25px_rgba(0,255,148,0.35)] transition-all"
                      data-testid="register-submit-button"
                    >
                      {loading ? <Loader2 className="w-4 h-4 animate-spin" /> : <>Create Account <ArrowRight className="w-4 h-4 ml-1" /></>}
                    </Button>
                  </form>
                </CardContent>
              </Card>
            </TabsContent>
          </Tabs>
        </div>
      </div>

      {/* Right - Visual */}
      <div
        className="hidden lg:flex flex-1 items-center justify-center relative overflow-hidden"
        style={{
          backgroundImage: `url(https://images.unsplash.com/photo-1725612218029-ae9961db0d96?crop=entropy&cs=srgb&fm=jpg&ixid=M3w3NDk1Nzd8MHwxfHNlYXJjaHw0fHxhYnN0cmFjdCUyMGRhcmslMjBkaWdpdGFsJTIwbmVvbiUyMG1lc2glMjBuZXR3b3JrJTIwYmFja2dyb3VuZHxlbnwwfHx8fDE3NzM2NTQ3OTl8MA&ixlib=rb-4.1.0&q=85)`,
          backgroundSize: "cover",
          backgroundPosition: "center",
        }}
      >
        <div className="absolute inset-0 bg-black/60" />
        <div className="relative z-10 text-center px-12">
          <div className="inline-flex items-center gap-2 px-4 py-2 rounded-full border border-[#00FF94]/20 bg-[#00FF94]/5 text-[#00FF94] text-sm mb-6">
            <Terminal className="w-4 h-4" />
            Powered by GPT-5.2
          </div>
          <h2 className="text-4xl font-bold text-white mb-4" style={{ fontFamily: "'Space Grotesk', sans-serif" }}>
            Write code faster.<br />Debug smarter.
          </h2>
          <p className="text-zinc-400 text-base max-w-md mx-auto leading-relaxed">
            AI-powered code generation and debugging assistant that helps you ship production-ready code in seconds.
          </p>
        </div>
      </div>
    </div>
  );
}
