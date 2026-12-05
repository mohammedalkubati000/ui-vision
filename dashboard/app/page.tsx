"use client";

import { useEffect, useMemo, useState } from "react";

type Result = {
  ssim: number;
  ssim_verdict: string;
  cnn_match_prob: number;
  cnn_verdict: string;
  verdict: string;
  agree: boolean;
  regions: number[][];
  image_size: number[];
  overlay_png: string;
};

type Example = { id: string; label: string; change: string };

const API = process.env.NEXT_PUBLIC_API_URL ?? "http://localhost:8000";
const MATCH = "High Match";

/** Button text: "colour → #45acaa" for a bug, "No real change 1" for a match pair. */
const NAMES: Record<string, string> = { bg: "colour", pad: "padding", weight: "font weight", radius: "corners", "font-size": "font size" };
function describeChange(ex: Example, all: Example[]) {
  if (ex.label === "match") {
    const n = all.filter((e) => e.label === "match").indexOf(ex) + 1;
    return `No real change ${n}`;
  }
  try {
    return Object.entries(JSON.parse(ex.change) as Record<string, string>)
      .map(([k, v]) => `${NAMES[k.replace(/^--/, "")] ?? k} → ${v}`)
      .join(", ");
  } catch {
    return ex.change;
  }
}

function Pill({ ok, children }: { ok: boolean; children: React.ReactNode }) {
  return (
    <span
      className={`inline-block rounded-full px-3 py-1 text-sm font-semibold ${
        ok ? "bg-green-100 text-green-800" : "bg-red-100 text-red-800"
      }`}
    >
      {children}
    </span>
  );
}

function Upload({
  step,
  label,
  hint,
  file,
  onChange,
}: {
  step: number;
  label: string;
  hint: string;
  file: File | null;
  onChange: (f: File | null) => void;
}) {
  const url = useMemo(() => (file ? URL.createObjectURL(file) : null), [file]);
  useEffect(() => () => { if (url) URL.revokeObjectURL(url); }, [url]);
  return (
    <div className="rounded-xl border border-gray-200 bg-white p-4 shadow-sm">
      <h2 className="font-semibold text-gray-900">
        <span className="mr-2 inline-flex h-6 w-6 items-center justify-center rounded-full bg-gray-900 text-xs text-white">
          {step}
        </span>
        {label}
      </h2>
      <p className="mb-3 mt-1 text-sm text-gray-500">{hint}</p>
      <div className="mb-3 flex h-40 items-center justify-center overflow-hidden rounded-lg bg-gray-100">
        {url ? (
          // eslint-disable-next-line @next/next/no-img-element
          <img src={url} alt={label} className="max-h-full max-w-full object-contain" />
        ) : (
          <span className="text-sm text-gray-500">No image yet</span>
        )}
      </div>
      <input
        type="file"
        accept="image/png,image/jpeg"
        aria-label={`Choose ${label}`}
        onChange={(e) => onChange(e.target.files?.[0] ?? null)}
        className="block w-full text-sm text-gray-700 file:mr-3 file:rounded-md file:border-0 file:bg-gray-900 file:px-3 file:py-2 file:text-sm file:text-white hover:file:bg-gray-700"
      />
    </div>
  );
}

export default function Home() {
  const [design, setDesign] = useState<File | null>(null);
  const [code, setCode] = useState<File | null>(null);
  const [result, setResult] = useState<Result | null>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [examples, setExamples] = useState<Example[]>([]);
  const [activeExample, setActiveExample] = useState<Example | null>(null);

  useEffect(() => {
    fetch(`${API}/examples`)
      .then((r) => (r.ok ? r.json() : []))
      .then(setExamples)
      .catch(() => setExamples([]));
  }, []);

  async function compare(d = design, c = code) {
    if (!d || !c) return;
    setLoading(true);
    setError(null);
    setResult(null);
    try {
      const form = new FormData();
      form.append("design", d);
      form.append("code", c);
      const res = await fetch(`${API}/compare`, { method: "POST", body: form });
      if (!res.ok) {
        const body = await res.json().catch(() => null);
        throw new Error(body?.detail ?? `Server error ${res.status}`);
      }
      setResult(await res.json());
    } catch (e) {
      setError(
        e instanceof TypeError
          ? "Could not reach the API. Start it with: uvicorn api:app --app-dir scripts --port 8000"
          : (e as Error).message,
      );
    } finally {
      setLoading(false);
    }
  }

  /** Load an example pair from the API and compare it straight away. */
  async function tryExample(ex: Example) {
    const get = async (kind: string) => {
      const blob = await (await fetch(`${API}/examples/${ex.id}/${kind}`)).blob();
      return new File([blob], `${ex.id}_${kind}.png`, { type: "image/png" });
    };
    const [d, c] = await Promise.all([get("design"), get("code")]);
    setDesign(d);
    setCode(c);
    setActiveExample(ex);
    compare(d, c);
  }

  const ok = result?.verdict === MATCH;

  return (
    <main className="min-h-screen bg-gray-50 px-5 py-10 text-gray-900">
      <div className="mx-auto max-w-4xl">
        <h1 className="text-3xl font-bold">UI-Vision</h1>
        <p className="mt-1 text-gray-600">
          Does the coded page look like the design? Upload both pictures and find out.
        </p>

        {examples.length > 0 && (
          <section className="mt-6">
            <p className="mb-2 text-sm font-semibold text-gray-700">No pictures? Try an example:</p>
            <div className="flex flex-wrap gap-2">
              {examples.map((ex) => (
                <button
                  key={ex.id}
                  onClick={() => tryExample(ex)}
                  className={`rounded-full border px-3 py-1.5 text-sm transition hover:border-gray-900 ${
                    activeExample?.id === ex.id ? "border-gray-900 bg-gray-900 text-white" : "border-gray-300 bg-white"
                  }`}
                >
                  {describeChange(ex, examples)}
                </button>
              ))}
            </div>
          </section>
        )}

        <div className="mt-6 grid gap-4 md:grid-cols-2">
          <Upload
            step={1}
            label="Design (Figma export)"
            hint="What it should look like."
            file={design}
            onChange={(f) => { setDesign(f); setActiveExample(null); }}
          />
          <Upload
            step={2}
            label="Code (screenshot)"
            hint="What the browser really shows."
            file={code}
            onChange={(f) => { setCode(f); setActiveExample(null); }}
          />
        </div>

        <button
          onClick={() => compare()}
          disabled={!design || !code || loading}
          className="mt-6 w-full rounded-lg bg-blue-600 px-4 py-3 font-semibold text-white transition hover:bg-blue-700 disabled:cursor-not-allowed disabled:bg-gray-300"
        >
          {loading ? "Comparing…" : "3 · Compare"}
        </button>

        {error && <p className="mt-4 rounded-lg bg-red-50 p-3 text-sm text-red-700" role="alert">{error}</p>}

        {result && (
          <section className="mt-8 space-y-4" aria-live="polite">
            {/* 1. The answer */}
            <div className={`rounded-xl border-2 p-6 ${ok ? "border-green-300 bg-green-50" : "border-red-300 bg-red-50"}`}>
              <p className="text-sm font-semibold uppercase tracking-wide text-gray-600">Result</p>
              <p className={`mt-1 text-3xl font-bold ${ok ? "text-green-800" : "text-red-800"}`}>
                {ok ? "✓ High Match — ready to ship" : "✗ Visual Mismatch — needs a fix"}
              </p>
              <p className="mt-2 text-sm text-gray-700">
                Decided by the CNN (it was more accurate on unseen components: 81% vs 74% for SSIM).
                {activeExample && (
                  <> Real answer for this example: <b>{activeExample.label}</b>.</>
                )}
              </p>
              {!result.agree && (
                <p className="mt-2 rounded-md bg-amber-100 px-3 py-2 text-sm text-amber-900">
                  The two methods disagree. Check this pair with your own eyes.
                </p>
              )}
            </div>

            {/* 2. Where */}
            {result.overlay_png && (
              <div className="rounded-xl border border-gray-200 bg-white p-5 shadow-sm">
                <h2 className="font-semibold">Where are the differences?</h2>
                <p className="mb-3 text-sm text-gray-500">
                  Red marks every pixel that changed — even tiny, harmless ones. The result above
                  decides if the change matters.
                </p>
                <div className="flex justify-center rounded-lg bg-gray-100 p-3">
                  {/* eslint-disable-next-line @next/next/no-img-element */}
                  <img
                    src={`data:image/png;base64,${result.overlay_png}`}
                    alt={`Code screenshot with ${result.regions.length} changed area(s) marked in red`}
                    className="max-h-80 max-w-full object-contain"
                  />
                </div>
                <p className="mt-2 text-sm text-gray-600">
                  {result.regions.length === 0
                    ? "No changed areas found."
                    : `${result.regions.length} changed area(s) found.`}
                </p>
              </div>
            )}

            {/* 3. The two methods */}
            <div className="grid gap-4 md:grid-cols-2">
              <div className="rounded-xl border border-gray-200 bg-white p-5 shadow-sm">
                <p className="text-sm text-gray-500">Deep learning (Siamese ResNet18)</p>
                <p className="my-2 text-3xl font-bold">{(result.cnn_match_prob * 100).toFixed(1)}%</p>
                <Pill ok={result.cnn_verdict === MATCH}>{result.cnn_verdict}</Pill>
                <p className="mt-3 text-xs text-gray-500">Chance that design and code match. 50% or more = match.</p>
              </div>
              <div className="rounded-xl border border-gray-200 bg-white p-5 shadow-sm">
                <p className="text-sm text-gray-500">Classic baseline (SSIM)</p>
                <p className="my-2 text-3xl font-bold">{result.ssim.toFixed(3)}</p>
                <Pill ok={result.ssim_verdict === MATCH}>{result.ssim_verdict}</Pill>
                <p className="mt-3 text-xs text-gray-500">Structure similarity, 1.0 = identical. 0.921 or more = match.</p>
              </div>
            </div>
          </section>
        )}

        <p className="mt-10 text-xs text-gray-500">
          Works best with component-sized pictures (up to 704×256 px). Bigger screenshots are shrunk to fit,
          which can hide small details.
        </p>
      </div>
    </main>
  );
}
