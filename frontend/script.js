const form = document.getElementById("scan-form");
const result = document.getElementById("result");
const submitButton = form.querySelector("button");

function escapeHtml(value) {
  return String(value)
    .replaceAll("&", "&amp;")
    .replaceAll("<", "&lt;")
    .replaceAll(">", "&gt;")
    .replaceAll('"', "&quot;")
    .replaceAll("'", "&#039;");
}

function setResultClass(name) {
  result.className = `result ${name || ""}`.trim();
}

form.addEventListener("submit", async (event) => {
  event.preventDefault();
  const formData = new FormData(form);
  const text = String(formData.get("text") || "").trim();

  if (!text) {
    setResultClass("suspicious");
    result.innerHTML = "<p class='alert'>Please paste a message first.</p><p class='muted'>SMS, email, WhatsApp, Hindi, English, and Hinglish are supported.</p>";
    return;
  }

  const payload = {
    channel: formData.get("channel"),
    sender: String(formData.get("sender") || "").trim() || null,
    text,
  };

  setResultClass("");
  result.innerHTML = "<p class='muted'>Analyzing the message...</p>";
  submitButton.disabled = true;

  try {
    const response = await fetch("/api/analyze", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(payload),
    });

    if (!response.ok) {
      throw new Error(`Server returned ${response.status}`);
    }

    const data = await response.json();
    const source = data.cloud || data.edge;
    const pills = (source.highlights || [])
      .map((item) => `<span class="pill">${escapeHtml(item.token)}</span>`)
      .join("");

    setResultClass(data.final_verdict);
    result.innerHTML = `
      <p class="alert">${escapeHtml(data.final_alert)}</p>
      <p><strong>Risk score:</strong> ${escapeHtml(data.final_risk_score)}</p>
      <p>${escapeHtml(source.simple_explanation)}</p>
      <p class="muted">${escapeHtml(data.next_step)}</p>
      <div class="highlights">${pills || "<span class='pill'>No risky words found</span>"}</div>
    `;
  } catch (error) {
    setResultClass("phishing");
    result.innerHTML = `
      <p class="alert">Could not reach the scanner.</p>
      <p class="muted">Make sure you are in /Users/adityasharma/Desktop/AISD Project and run: python -m uvicorn backend.app.main:app --reload</p>
      <p>${escapeHtml(error.message)}</p>
    `;
  } finally {
    submitButton.disabled = false;
  }
});
