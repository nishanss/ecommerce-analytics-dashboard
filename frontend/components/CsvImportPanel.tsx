"use client";

import { useRef, useState } from "react";
import { uploadOrdersCsv, ApiError } from "@/lib/api";

export default function CsvImportPanel({ onImported }: { onImported: () => void }) {
  const inputRef = useRef<HTMLInputElement>(null);
  const [status, setStatus] = useState<string | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [busy, setBusy] = useState(false);

  async function handleFile(file: File) {
    setBusy(true);
    setError(null);
    setStatus(null);
    try {
      const result = await uploadOrdersCsv(file);
      setStatus(result.message);
      onImported();
    } catch (err) {
      setError(err instanceof ApiError ? err.message : "Import failed. Check the file and try again.");
    } finally {
      setBusy(false);
      if (inputRef.current) inputRef.current.value = "";
    }
  }

  return (
    <div className="bg-panel border border-border rounded-xl p-4">
      <h2 className="text-sm text-muted uppercase tracking-wider mb-3">Import historical orders</h2>
      <p className="text-xs text-muted mb-3">
        Upload a CSV with columns: <code className="font-mono text-ink/80">product_title, quantity, unit_price, region</code>
        . Rows that fail validation are skipped, not silently dropped — you'll see exactly how many.
      </p>

      <label className="inline-flex items-center gap-2 text-sm bg-panel-alt border border-border rounded-lg px-3 py-2 cursor-pointer hover:border-amber transition-colors w-fit">
        <span aria-hidden="true">⇪</span>
        {busy ? "Importing…" : "Choose CSV file"}
        <input
          ref={inputRef}
          type="file"
          accept=".csv"
          className="sr-only"
          disabled={busy}
          onChange={(e) => {
            const file = e.target.files?.[0];
            if (file) handleFile(file);
          }}
        />
      </label>

      {status && (
        <p role="status" className="text-xs text-teal mt-3">
          {status}
        </p>
      )}
      {error && (
        <p role="alert" className="text-xs text-alert mt-3">
          {error}
        </p>
      )}
    </div>
  );
}
