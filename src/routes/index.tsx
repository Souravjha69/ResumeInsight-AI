import { createFileRoute } from "@tanstack/react-router";
import { useRef, useState } from "react";
import scanOverlay from "@/assets/scan-overlay.jpg";

type TipKind = "success" | "info" | "warning" | "critical";
type Tip = [TipKind, string];

interface AnalysisResult {
  category: string;
  ats_score: number;
  ats_breakdown: Record<string, { score: number; max: number; found?: string[]; missing?: string[] }>;
  ats_tips: Tip[];
  jd_score: number | null;
  jd_breakdown: Record<string, { score: number; max: number }> | null;
  jd_tips: Tip[] | null;
}

const TIP_COLOR: Record<TipKind, string> = {
  success: "bg-emerald-400",
  info: "bg-sky-400",
  warning: "bg-amber-400",
  critical: "bg-rose-400",
};

export const Route = createFileRoute("/")({
  head: () => ({
    meta: [
      { title: "RE-SCAN — JD-Based Resume ATS Analyzer" },
      {
        name: "description",
        content:
          "Upload your resume and a job description to instantly see your ATS match score, missing keywords, and AI-powered suggestions to land more interviews.",
      },
      { property: "og:title", content: "RE-SCAN — JD-Based Resume ATS Analyzer" },
      {
        property: "og:description",
        content: "Instantly score your resume against any job description with AI-powered ATS analysis.",
      },
    ],
  }),
  component: Index,
});

function Index() {
  const [fileName, setFileName] = useState<string | null>(null);
  const [file, setFile] = useState<File | null>(null);
  const [jd, setJd] = useState("");
  const [loading, setLoading] = useState(false);
  const [result, setResult] = useState<AnalysisResult | null>(null);
  const [error, setError] = useState<string | null>(null);
  const inputRef = useRef<HTMLInputElement>(null);

  const handleFileChange = (e: React.ChangeEvent<HTMLInputElement>) => {
    const f = e.target.files?.[0] ?? null;
    setFile(f);
    setFileName(f?.name ?? null);
    setResult(null);
    setError(null);
  };

  const handleGenerate = async () => {
    if (!file) return;
    setLoading(true);
    setError(null);
    setResult(null);

    const form = new FormData();
    form.append("resume", file);
    if (jd.trim()) form.append("jd", jd.trim());

    try {
      const res = await fetch("/api/analyze", { method: "POST", body: form });
      if (!res.ok) {
        const body = await res.json().catch(() => ({ detail: "Unknown error" }));
        throw new Error(body.detail ?? "Analysis failed");
      }
      setResult(await res.json());
    } catch (e: unknown) {
      setError(e instanceof Error ? e.message : "Something went wrong");
    } finally {
      setLoading(false);
    }
  };

  const score = result?.ats_score ?? 0;
  const jdScore = result?.jd_score ?? null;

  const kwMatch = result?.ats_breakdown["Keyword Match"] ?? null;
  const keywordPct = kwMatch ? Math.round((kwMatch.score / kwMatch.max) * 100) : 0;
  const kwFound = kwMatch?.found ?? [];
  const kwMissing = kwMatch?.missing ?? [];

  const allTips: Tip[] = result
    ? [...(result.ats_tips ?? []), ...(result.jd_tips ?? [])]
    : [];

  return (
    <div className="min-h-screen bg-background text-foreground font-body selection:bg-accent-primary/20">
      {/* Ambient glows */}
      <div className="pointer-events-none fixed inset-0 -z-10 overflow-hidden">
        <div className="absolute top-[-10%] left-[-10%] h-[50%] w-[50%] rounded-full bg-accent-primary/10 blur-[140px]" />
        <div className="absolute bottom-[-10%] right-[-10%] h-[50%] w-[50%] rounded-full bg-accent-secondary/20 blur-[140px]" />
        <div className="absolute top-1/3 right-1/4 h-[30%] w-[30%] rounded-full bg-accent-secondary/10 blur-[120px]" />
      </div>

      {/* Nav */}
      <nav className="sticky top-0 z-50 border-b border-border/40 bg-white/40 backdrop-blur-md">
        <div className="mx-auto flex max-w-7xl items-center justify-between px-6 py-4 md:px-8">
          <div className="flex items-center gap-2">
            <div className="size-8 rounded-lg bg-gradient-to-tr from-accent-primary to-accent-secondary shadow-lg shadow-accent-primary/20" />
            <span className="font-display text-xl font-bold tracking-tight">RE-SCAN</span>
          </div>
          <div className="hidden items-center gap-8 text-sm font-semibold text-muted-foreground md:flex">
            <a href="#how" className="transition-colors hover:text-accent-primary">
              Methodology
            </a>
            <a href="#enterprise" className="transition-colors hover:text-accent-primary">
              Enterprise
            </a>
          </div>
        </div>
      </nav>

      <main className="mx-auto max-w-7xl px-6 pt-16 pb-24 md:px-8">
        {/* Hero */}
        <section className="mb-20 text-center">
          <div className="mb-6 inline-flex items-center gap-2 rounded-full border border-emerald-200 bg-emerald-100 px-3 py-1 text-[10px] font-bold uppercase tracking-widest text-emerald-700">
            <span className="relative flex h-2 w-2">
              <span className="absolute inline-flex h-full w-full animate-ping rounded-full bg-emerald-400 opacity-75" />
              <span className="relative inline-flex h-2 w-2 rounded-full bg-emerald-500" />
            </span>
            AI Analysis Live
          </div>
          <h1 className="mb-6 font-display text-5xl font-extrabold leading-tight tracking-tight md:text-7xl">
            Outsmart the{" "}
            <span className="bg-gradient-to-r from-accent-primary to-accent-secondary bg-clip-text text-transparent">
              ATS algorithm
            </span>
          </h1>
          <p className="mx-auto max-w-2xl text-lg leading-relaxed text-muted-foreground">
            Your resume is data. Upload it alongside any job description and our AI returns a
            precision-engineered match score, missing keywords, and surgical suggestions.
          </p>
        </section>

        {/* Interaction zone */}
        <section className="grid items-start gap-10 lg:grid-cols-2">
          {/* Upload panel */}
          <div className="rounded-3xl border border-white bg-white/60 p-1 shadow-[0_32px_64px_-16px_rgba(0,0,0,0.08)] backdrop-blur-2xl">
            <div className="space-y-8 p-8">
              {/* Resume upload */}
              <div>
                <div className="mb-4 flex items-end justify-between">
                  <label className="text-[10px] font-bold uppercase tracking-widest text-accent-primary">
                    01 / Upload Resume
                  </label>
                  <span className="text-[10px] font-medium text-muted-foreground">PDF or TXT (MAX 5MB)</span>
                </div>
                <button
                  type="button"
                  onClick={() => inputRef.current?.click()}
                  className="group relative flex w-full cursor-pointer flex-col items-center justify-center gap-4 rounded-2xl border-2 border-dashed border-border bg-white/20 p-12 transition-all hover:border-accent-primary hover:bg-emerald-50/30"
                >
                  <div className="flex size-14 items-center justify-center rounded-2xl bg-emerald-50 text-accent-primary shadow-sm transition-transform group-hover:scale-110">
                    <span className="text-2xl font-light">+</span>
                  </div>
                  <div className="text-center">
                    <p className="text-sm font-semibold text-foreground">
                      {fileName ?? "Drop your document here"}
                    </p>
                    <p className="mt-1 text-xs text-muted-foreground">
                      {fileName ? "Click to choose a different file" : "or click to browse files"}
                    </p>
                  </div>
                  <input
                    ref={inputRef}
                    type="file"
                    accept=".pdf,.txt"
                    className="hidden"
                    onChange={handleFileChange}
                  />
                </button>
              </div>

              {/* JD textarea */}
              <div>
                <label className="mb-4 block text-[10px] font-bold uppercase tracking-widest text-accent-primary">
                  02 / Target Job Description{" "}
                  <span className="font-normal normal-case tracking-normal text-muted-foreground">
                    (optional — unlocks JD match score)
                  </span>
                </label>
                <textarea
                  value={jd}
                  onChange={(e) => setJd(e.target.value)}
                  className="h-44 w-full resize-none rounded-2xl border border-border bg-white/40 p-5 text-sm text-foreground shadow-inner transition-all focus:border-accent-primary focus:outline-none focus:ring-4 focus:ring-accent-primary/10"
                  placeholder="Paste the target job description here..."
                />
              </div>

              {/* Error */}
              {error && (
                <div className="rounded-xl border border-rose-200 bg-rose-50 px-5 py-3 text-sm text-rose-600">
                  {error}
                </div>
              )}

              {/* CTA */}
              <button
                onClick={handleGenerate}
                disabled={!file || loading}
                className="w-full rounded-2xl bg-primary py-5 font-display font-bold text-primary-foreground shadow-xl shadow-primary/10 transition-all hover:scale-[1.01] hover:bg-accent-primary active:scale-[0.99] disabled:cursor-not-allowed disabled:opacity-50 disabled:hover:scale-100"
              >
                {loading ? (
                  <span className="flex items-center justify-center gap-2">
                    <span className="inline-block h-4 w-4 animate-spin rounded-full border-2 border-white/30 border-t-white" />
                    Analysing…
                  </span>
                ) : (
                  "GENERATE SCORE"
                )}
              </button>
            </div>
          </div>

          {/* Results panel */}
          <div className="space-y-8">
            <div className="rounded-3xl border border-white bg-white/60 p-8 shadow-[0_32px_64px_-16px_rgba(0,0,0,0.08)] backdrop-blur-2xl">
              <div className="mb-10 flex items-center justify-between">
                <h2 className="font-display text-2xl">Intelligence Report</h2>
                {result ? (
                  <span className="rounded-full border border-emerald-200 bg-emerald-50 px-3 py-1 text-[10px] font-bold uppercase tracking-widest text-emerald-700">
                    {result.category}
                  </span>
                ) : (
                  <div className="flex size-10 items-center justify-center rounded-full border border-emerald-100 bg-emerald-50 text-emerald-600">
                    <span className="text-xs">●</span>
                  </div>
                )}
              </div>

              {/* Empty state */}
              {!result && !loading && (
                <div className="flex flex-col items-center justify-center py-16 text-center">
                  <div className="mb-4 flex size-16 items-center justify-center rounded-2xl border-2 border-dashed border-border text-2xl text-muted-foreground">
                    ◈
                  </div>
                  <p className="text-sm font-semibold text-foreground">Upload a resume to see your score</p>
                  <p className="mt-1 text-xs text-muted-foreground">Results will appear here after analysis</p>
                </div>
              )}

              {/* Loading state */}
              {loading && (
                <div className="flex flex-col items-center justify-center gap-4 py-16">
                  <div className="relative size-20">
                    <div className="absolute inset-0 rounded-full border-[6px] border-emerald-50" />
                    <div className="absolute inset-0 animate-spin rounded-full border-[6px] border-accent-primary border-t-transparent" />
                  </div>
                  <p className="text-sm font-semibold text-foreground">Analysing your resume…</p>
                  <p className="text-xs text-muted-foreground">Running ML model + ATS scoring</p>
                </div>
              )}

              {/* Real results */}
              {result && (
                <>
                  <div className="mb-12 flex flex-col items-center gap-10 md:flex-row">
                    {/* Score gauges */}
                    <div className="flex flex-col items-center gap-6">
                      {/* ATS gauge */}
                      <div className="group relative size-40">
                        <div className="absolute inset-0 rounded-full border-[10px] border-emerald-50" />
                        <div
                          className="absolute inset-0 rounded-full border-[10px] border-accent-primary border-t-transparent transition-transform duration-1000"
                          style={{ transform: `rotate(${-135 + (score / 100) * 270}deg)` }}
                        />
                        <div className="absolute inset-0 flex flex-col items-center justify-center">
                          <span className="font-display text-5xl font-bold">{score}</span>
                          <span className="mt-1 text-[10px] font-bold uppercase tracking-widest text-muted-foreground">
                            ATS Score
                          </span>
                        </div>
                      </div>

                      {/* JD score badge */}
                      {jdScore !== null && (
                        <div className="flex flex-col items-center gap-0.5 rounded-2xl border border-emerald-200 bg-emerald-50 px-6 py-3">
                          <span className="text-[10px] font-bold uppercase tracking-widest text-muted-foreground">
                            JD Match
                          </span>
                          <span className="font-display text-3xl font-bold text-accent-primary">
                            {jdScore}
                          </span>
                          <span className="text-xs text-muted-foreground">/ 100</span>
                        </div>
                      )}
                    </div>

                    <div className="w-full flex-1 space-y-5">
                      {/* Keyword saturation */}
                      <div>
                        <div className="mb-2 flex justify-between text-xs font-bold uppercase tracking-wider">
                          <span className="text-muted-foreground">Keyword Saturation</span>
                          <span className="text-accent-primary">{keywordPct}%</span>
                        </div>
                        <div className="h-2 w-full overflow-hidden rounded-full bg-emerald-50">
                          <div
                            className="h-full bg-gradient-to-r from-accent-primary to-accent-secondary transition-all duration-700"
                            style={{ width: `${keywordPct}%` }}
                          />
                        </div>
                      </div>

                      {/* Other breakdown bars */}
                      {Object.entries(result.ats_breakdown)
                        .filter(([name]) => name !== "Keyword Match")
                        .map(([name, data]) => {
                          const pct = Math.round((data.score / data.max) * 100);
                          return (
                            <div key={name}>
                              <div className="mb-1 flex justify-between text-xs font-bold uppercase tracking-wider">
                                <span className="text-muted-foreground">{name}</span>
                                <span className="text-accent-primary">
                                  {data.score}/{data.max}
                                </span>
                              </div>
                              <div className="h-1.5 w-full overflow-hidden rounded-full bg-emerald-50">
                                <div
                                  className="h-full bg-gradient-to-r from-accent-primary to-accent-secondary transition-all duration-700"
                                  style={{ width: `${pct}%` }}
                                />
                              </div>
                            </div>
                          );
                        })}

                      {/* Score label badge */}
                      <div className="flex items-center justify-between rounded-xl border border-border/60 bg-white p-4 shadow-sm">
                        <span className="text-sm text-muted-foreground">Score Label</span>
                        <span
                          className={`rounded px-2 py-1 text-xs font-bold ${
                            score >= 80
                              ? "bg-emerald-50 text-emerald-600"
                              : score >= 60
                                ? "bg-amber-50 text-amber-600"
                                : "bg-rose-50 text-rose-600"
                          }`}
                        >
                          {score >= 80
                            ? "EXCELLENT"
                            : score >= 60
                              ? "GOOD"
                              : score >= 40
                                ? "FAIR"
                                : "NEEDS WORK"}
                        </span>
                      </div>
                    </div>
                  </div>

                  {/* Keyword chips */}
                  {(kwFound.length > 0 || kwMissing.length > 0) && (
                    <div className="mb-6">
                      <h3 className="mb-3 text-[10px] font-bold uppercase tracking-widest text-muted-foreground">
                        Keyword Alignment
                      </h3>
                      <div className="flex flex-wrap gap-2">
                        {kwFound.map((k) => (
                          <span
                            key={k}
                            className="rounded-full border border-emerald-200 bg-emerald-50 px-3 py-1.5 text-xs font-medium text-emerald-700"
                          >
                            {k}
                          </span>
                        ))}
                        {kwMissing.map((k) => (
                          <span
                            key={k}
                            className="rounded-full border border-rose-200 bg-rose-50 px-3 py-1.5 text-xs font-medium text-rose-600"
                          >
                            {k}
                          </span>
                        ))}
                      </div>
                    </div>
                  )}

                  {/* Tips */}
                  {allTips.length > 0 && (
                    <div className="grid gap-4">
                      {allTips.map(([kind, msg], i) => (
                        <div
                          key={i}
                          className="group rounded-2xl border border-border/60 bg-white p-5 shadow-sm transition-all hover:border-emerald-200"
                        >
                          <div className="flex gap-4">
                            <div
                              className={`mt-1.5 size-2 shrink-0 rounded-full ${TIP_COLOR[kind] ?? "bg-gray-400"}`}
                            />
                            <p className="text-xs leading-relaxed text-muted-foreground">{msg}</p>
                          </div>
                        </div>
                      ))}
                    </div>
                  )}
                </>
              )}
            </div>

            {/* Scan overlay image */}
            <div className="overflow-hidden rounded-3xl border border-border/60 bg-white p-2 shadow-sm">
              <img
                src={scanOverlay}
                alt="AI visual scan overlay of a resume with emerald highlights"
                width={1280}
                height={544}
                loading="lazy"
                className="aspect-[21/9] w-full rounded-2xl object-cover"
              />
            </div>
          </div>
        </section>
      </main>

      <footer className="border-t border-border/60 py-12">
        <div className="mx-auto flex max-w-7xl flex-col items-center justify-between gap-8 px-6 md:flex-row md:px-8">
          <div className="text-[10px] font-bold uppercase tracking-[0.2em] text-muted-foreground">
            © 2026 RE-SCAN Analytics · Built for professionals
          </div>
          <div className="flex items-center gap-4">
            <div className="size-2 rounded-full bg-emerald-500" />
            <div className="h-px w-12 bg-border" />
            <span className="text-[10px] font-bold uppercase text-muted-foreground">Local & Private</span>
          </div>
        </div>
      </footer>
    </div>
  );
}
