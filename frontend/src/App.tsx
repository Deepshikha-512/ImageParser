import { ChangeEvent, FormEvent, useState } from "react";

type ParsedImage = {
  id: string;
  original_filename: string | null;
  image_text: string | null;
  created_at: string;
};

type ParseResponse = {
  image: ParsedImage;
  extracted_text: string;
};

const API_BASE_URL = "http://localhost:8000/api";

export default function App() {
  const [file, setFile] = useState<File | null>(null);
  const [isSubmitting, setIsSubmitting] = useState(false);
  const [isLoadingHistory, setIsLoadingHistory] = useState(false);
  const [showHistory, setShowHistory] = useState(false);
  const [error, setError] = useState("");
  const [result, setResult] = useState<ParseResponse | null>(null);
  const [historyItems, setHistoryItems] = useState<ParsedImage[]>([]);

  const onFileChange = (event: ChangeEvent<HTMLInputElement>) => {
    setResult(null);
    setError("");
    setFile(event.target.files?.[0] ?? null);
  };

  const onSubmit = async (event: FormEvent<HTMLFormElement>) => {
    event.preventDefault();
    if (!file) {
      setError("Select an image before uploading.");
      return;
    }

    setIsSubmitting(true);
    setError("");

    try {
      const formData = new FormData();
      formData.append("file", file);

      const response = await fetch(`${API_BASE_URL}/images/upload`, {
        method: "POST",
        body: formData
      });

      if (!response.ok) {
        const body = await response.json().catch(() => null);
        throw new Error(body?.detail ?? "Upload failed.");
      }

      const body = (await response.json()) as ParseResponse;
      setResult(body);
      setHistoryItems((current) => [body.image, ...current]);
    } catch (submitError) {
      setError(
        submitError instanceof Error ? submitError.message : "Unexpected error."
      );
    } finally {
      setIsSubmitting(false);
    }
  };

  const loadHistory = async () => {
    setIsLoadingHistory(true);
    setError("");

    try {
      const response = await fetch(`${API_BASE_URL}/images`);

      if (!response.ok) {
        const body = await response.json().catch(() => null);
        throw new Error(body?.detail ?? "Could not load upload history.");
      }

      const body = (await response.json()) as ParsedImage[];
      setHistoryItems(body);
      setShowHistory(true);
    } catch (historyError) {
      setError(
        historyError instanceof Error
          ? historyError.message
          : "Unexpected error while loading history."
      );
    } finally {
      setIsLoadingHistory(false);
    }
  };

  const onHistoryToggle = async () => {
    if (showHistory) {
      setShowHistory(false);
      return;
    }

    await loadHistory();
  };

  return (
    <main className="page-shell">
      <section className="hero-card">
        <p className="eyebrow">Vision OCR pipeline</p>
        <h1>Upload an image and extract its text.</h1>
        <p className="subtitle">
          This UI sends the image to the FastAPI backend, stores the file, runs
          vision parsing, and saves the extracted text in PostgreSQL.
        </p>

        <form className="upload-form" onSubmit={onSubmit}>
          <label className="upload-zone">
            <input
              type="file"
              accept="image/png,image/jpeg,image/webp,image/bmp,image/tiff"
              onChange={onFileChange}
            />
            <span>{file ? file.name : "Choose an image to parse"}</span>
          </label>
          <button type="submit" disabled={isSubmitting}>
            {isSubmitting ? "Parsing..." : "Upload and Parse"}
          </button>
        </form>

        <div className="action-row">
          <button
            className="secondary-button"
            type="button"
            disabled={isLoadingHistory}
            onClick={onHistoryToggle}
          >
            {showHistory
              ? "Hide History"
              : isLoadingHistory
                ? "Loading History..."
                : "View History"}
          </button>
        </div>

        {error ? <p className="error-text">{error}</p> : null}

        {result ? (
          <section className="result-card">
            <div className="result-row">
              <strong>Saved file</strong>
              <span>{result.image.original_filename ?? "Untitled"}</span>
            </div>
            <div className="result-row">
              <strong>Created at</strong>
              <span>{new Date(result.image.created_at).toLocaleString()}</span>
            </div>
            <div className="result-block">
              <strong>Extracted text</strong>
              <pre>{result.extracted_text}</pre>
            </div>
          </section>
        ) : null}

        {showHistory ? (
          <section className="history-card">
            <div className="history-header">
              <h2>Upload History</h2>
              <span>{historyItems.length} item(s)</span>
            </div>

            {historyItems.length === 0 ? (
              <p className="empty-state">No uploads yet.</p>
            ) : (
              <div className="history-list">
                {historyItems.map((item) => (
                  <article className="history-item" key={item.id}>
                    <div className="result-row">
                      <strong>Saved file</strong>
                      <span>{item.original_filename ?? "Untitled"}</span>
                    </div>
                    <div className="result-row">
                      <strong>Created at</strong>
                      <span>{new Date(item.created_at).toLocaleString()}</span>
                    </div>
                    <div className="result-block">
                      <strong>Extracted text</strong>
                      <pre>{item.image_text ?? "No text extracted."}</pre>
                    </div>
                  </article>
                ))}
              </div>
            )}
          </section>
        ) : null}
      </section>
    </main>
  );
}
