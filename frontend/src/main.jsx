import { StrictMode, useEffect, useRef, useState } from "react";
import { createRoot } from "react-dom/client";
import "./styles.css";

const API_URL = import.meta.env.VITE_API_URL || "/api";

const initialForm = {
  device_type: "Smartphone",
  device_functional: "Yes",
  screen_cracked: "No",
  screen_physically_damaged: "No",
  touchscreen_responsive: "Unknown",
  liquid_damage: "No",
  charging_port_damaged: "Unknown",
  charging_port_loose: "Unknown",
  cosmetic_damage: "Unknown",
  battery_swollen: "Unknown",
  battery_health: "Unknown",
  overheating: "Unknown",
  charging_reliable: "Unknown",
  essential_component_functional: "Unknown",
  software_updates_supported: "Unknown",
  performance_suitable: "Unknown",
  imei_status: "Unknown",
  ownership_verified: "Unknown",
  ownership_mismatch: "Unknown",
  ownership_information_sufficient: "Unknown",
  account_lock_present: "Unknown",
  proof_of_purchase_available: "Unknown",
  purchase_documentation_available: "Unknown",
  seller_allows_inspection: "Unknown",
  seller_misrepresented_device: "Unknown",
  seller_reputation: "Unknown",
  repair_history_disclosed: "Unknown",
  repair_quality: "Unknown",
  replacement_component_quality_known: "Unknown",
  warranty_documentation_available: "Unknown",
  parts_availability: "Unknown",
  return_policy: "Unknown",
  asking_price_high: "Unknown",
  asking_price_available: "Unknown",
  asking_price: "",
  estimated_repair_expenses_available: "Unknown",
  estimated_repair_expenses: "",
  reasonable_device_value: "",
  seller_open_to_negotiation: "Unknown",
};

const groups = [
  {
    name: "Condition",
    description: "Review condition and basic function.",
    fields: [
      ["device_functional", "Does the device function normally?"],
      ["screen_cracked", "Is the screen cracked or physically damaged?"],
      ["screen_physically_damaged", "Is there other serious screen damage?"],
      ["touchscreen_responsive", "Does the touchscreen respond correctly?"],
      ["liquid_damage", "Is there any liquid or moisture damage?"],
      ["charging_port_damaged", "Is the charging port damaged?"],
      ["charging_port_loose", "Is the charging port loose?"],
      ["cosmetic_damage", "Are there minor scratches or cosmetic marks?"],
    ],
  },
  {
    name: "Technical",
    description: "Review battery, charging, and key components.",
    fields: [
      ["battery_swollen", "Is the battery swollen?"],
      ["battery_health", "What is the battery health?"],
      ["overheating", "Does the device overheat abnormally?"],
      ["charging_reliable", "Does the device charge reliably?"],
      ["essential_component_functional", "Do all essential components work?"],
      ["software_updates_supported", "Are software and security updates supported?"],
      ["performance_suitable", "Does performance meet your intended use?"],
    ],
  },
  {
    name: "Ownership",
    description: "Check identity details and the ownership trail.",
    fields: [
      ["imei_status", "What is the IMEI status?"],
      ["ownership_verified", "Is ownership verified?"],
      ["ownership_mismatch", "Do identity details mismatch the documents?"],
      ["ownership_information_sufficient", "Is ownership information sufficient?"],
      ["account_lock_present", "Is an account or activation lock present?"],
      ["proof_of_purchase_available", "Is proof of purchase available?"],
      ["purchase_documentation_available", "Is original purchase documentation available?"],
    ],
  },
  {
    name: "Seller & repairs",
    description: "Review seller transparency and repair quality.",
    fields: [
      ["seller_allows_inspection", "Does the seller allow inspection?"],
      ["seller_misrepresented_device", "Has the seller hidden defects or misrepresented the device?"],
      ["seller_reputation", "How would you rate the seller's reputation?"],
      ["repair_history_disclosed", "Has the seller disclosed repair history?"],
      ["repair_quality", "What is the quality of previous repairs?"],
      ["replacement_component_quality_known", "Is replacement component quality known?"],
      ["warranty_documentation_available", "Is warranty documentation available?"],
      ["parts_availability", "Are replacement parts readily available?"],
      ["return_policy", "What after-sale return protection is offered?"],
    ],
  },
  {
    name: "Value",
    description: "Compare price, repairs, and device value.",
    fields: [
      ["asking_price_high", "Is the asking price high for the market?"],
      ["asking_price_available", "Is the asking price known?"],
      ["asking_price", "What is the asking price?"],
      ["estimated_repair_expenses_available", "Are repair expenses estimated?"],
      ["estimated_repair_expenses", "What are estimated repair expenses?"],
      ["reasonable_device_value", "What is the reasonable device value?"],
      ["seller_open_to_negotiation", "Is the seller open to negotiation?"],
    ],
  },
];

const questionExplanations = {
  device_type: "The device category determines which checks apply; for example, IMEI and touchscreen checks are specific to smartphones.",
  device_functional: "Basic operation affects whether the device can be used as intended and whether its condition needs closer review.",
  screen_cracked: "Screen damage can reduce visibility and usability, and may add a substantial repair cost.",
  screen_physically_damaged: "This helps distinguish serious display damage from minor cosmetic wear that may not affect use.",
  touchscreen_responsive: "A smartphone screen can look intact while touch failure still prevents normal operation.",
  liquid_damage: "Moisture can cause hidden internal damage and later failures even when the outside looks normal.",
  charging_port_damaged: "A damaged port can make charging unreliable or impossible and may require repair.",
  charging_port_loose: "A loose connection can interrupt charging and indicate wear in the charging system.",
  cosmetic_damage: "Minor marks help assess appearance and value without treating cosmetic wear as a major functional fault.",
  battery_swollen: "Battery swelling is a serious safety warning, not just a battery-life issue.",
  battery_health: "Battery health helps estimate remaining runtime and whether replacement cost should affect value.",
  overheating: "Abnormal heat may point to a battery, cooling, or other hardware problem and can be a safety concern.",
  charging_reliable: "Charging behavior helps reveal battery, cable, port, or charging-circuit faults.",
  essential_component_functional: "Failures in key components can limit everyday use and create repair expenses.",
  software_updates_supported: "Ongoing updates affect security and how long the device can remain practical to use.",
  performance_suitable: "This checks whether the device's speed and capability fit the work you need it to do.",
  imei_status: "A smartphone's IMEI check can reveal whether the device identity is blocked or otherwise problematic.",
  ownership_verified: "A verified ownership trail helps establish that the seller has the right to sell the device.",
  ownership_mismatch: "A mismatch between device identity and documents can indicate unresolved ownership or identity risk.",
  ownership_information_sufficient: "This confirms whether the available documents and identity details are enough to assess the seller's right to sell.",
  account_lock_present: "An activation or account lock may prevent you from setting up and using the device after purchase.",
  proof_of_purchase_available: "Proof of purchase supports the device's ownership history and transaction transparency.",
  purchase_documentation_available: "An original invoice or receipt can help verify where the device came from.",
  seller_allows_inspection: "Inspecting the device before payment helps uncover defects that a seller's description may miss.",
  seller_misrepresented_device: "Accurate disclosure is important because withheld defects make the assessment less trustworthy.",
  seller_reputation: "Seller history can help indicate whether claims about the device are reliable.",
  repair_history_disclosed: "Repair history can reveal prior failures and changes that may affect reliability.",
  repair_quality: "Repair quality helps assess whether previous work is likely to hold up.",
  replacement_component_quality_known: "Knowing replacement-part quality helps estimate reliability and future repair risk.",
  warranty_documentation_available: "Warranty documents show whether any repair protection may still apply.",
  parts_availability: "Parts availability affects how practical and costly future repairs may be.",
  return_policy: "Return protection can limit your exposure if a defect appears after purchase.",
  asking_price_high: "Comparing the asking price with market value helps identify when negotiation may be appropriate.",
  asking_price_available: "A known asking price is needed to calculate the device's effective purchase cost.",
  asking_price: "The amount lets the system compare purchase cost with repairs and reasonable device value.",
  estimated_repair_expenses_available: "Repair estimates help distinguish an unknown cost from a confirmed repair budget.",
  estimated_repair_expenses: "Expected repair expenses are added to the asking price when evaluating total cost.",
  reasonable_device_value: "A reasonable market value provides a reference for judging whether total cost is worthwhile.",
  seller_open_to_negotiation: "This indicates whether a price concern could potentially be addressed through negotiation.",
};

const numericFields = new Set([
  "asking_price",
  "estimated_repair_expenses",
  "reasonable_device_value",
]);

const optionsFor = (name) => {
  if (name === "battery_health") return ["Good", "Poor", "Unknown"];
  if (name === "imei_status") return ["Clear", "Blacklisted", "Unknown"];
  if (name === "seller_reputation") return ["Good", "Poor", "Unknown"];
  if (name === "repair_quality") return ["Good", "Poor", "Unknown"];
  if (name === "parts_availability") return ["Good", "Poor", "Unknown"];
  if (name === "return_policy") return ["Available", "None", "Unknown"];
  return ["Yes", "No", "Unknown"];
};

const stepLabels = ["Condition", "Technical", "Ownership", "Seller", "Value"];
const recommendationClasses = {
  Buy: "buy",
  "Buy with Caution": "caution",
  Negotiate: "negotiate",
  "Insufficient Information": "insufficient",
  Avoid: "avoid",
};
const recommendationMarks = {
  Buy: "✓",
  "Buy with Caution": "!",
  Negotiate: "↗",
  "Insufficient Information": "?",
  Avoid: "×",
};

function apiErrorMessage(detail, fallback) {
  if (typeof detail?.detail === "string") return detail.detail;
  if (Array.isArray(detail?.detail)) {
    const messages = detail.detail
      .map((item) => item?.msg)
      .filter((message) => typeof message === "string");
    if (messages.length) return messages.join(" ");
  }
  return fallback;
}

function formatRequestError(error, fallback) {
  const message = error instanceof Error && error.message ? error.message : fallback;
  const sentence = /[.!?]$/.test(message) ? message : `${message}.`;
  return error instanceof TypeError
    ? `${sentence} Check that the ReBuyIQ API is running.`
    : sentence;
}

function App() {
  const [form, setForm] = useState(initialForm);
  const formRef = useRef(initialForm);
  const [step, setStep] = useState(0);
  const [result, setResult] = useState(null);
  const [history, setHistory] = useState([]);
  const [formError, setFormError] = useState("");
  const [historyError, setHistoryError] = useState("");
  const [loading, setLoading] = useState(false);
  const [historyLoading, setHistoryLoading] = useState(true);
  const [historyRefresh, setHistoryRefresh] = useState(0);
  const [theme, setTheme] = useState("dark");

  const group = groups[step];
  const progress = Math.round(((step + 1) / groups.length) * 100);
  const visibleFields = group.fields.filter(
    ([name]) => form.device_type !== "Laptop" || !["touchscreen_responsive", "imei_status"].includes(name),
  );

  useEffect(() => {
    document.documentElement.dataset.theme = theme;
    const themeColor = document.querySelector('meta[name="theme-color"]');
    if (themeColor) themeColor.setAttribute("content", theme === "dark" ? "#101713" : "#f3f5f2");
  }, [theme]);

  useEffect(() => {
    const controller = new AbortController();
    setHistoryLoading(true);
    setHistoryError("");

    fetch(`${API_URL}/assessments?limit=8`, { signal: controller.signal })
      .then((response) => {
        if (!response.ok) throw new Error("Unable to load assessment history.");
        return response.json();
      })
      .then((items) => {
        if (!Array.isArray(items)) throw new Error("The assessment history response was invalid.");
        setHistory(items);
      })
      .catch((requestError) => {
        if (!controller.signal.aborted) {
          setHistoryError(formatRequestError(requestError, "Assessment history could not be loaded"));
        }
      })
      .finally(() => {
        if (!controller.signal.aborted) setHistoryLoading(false);
      });

    return () => controller.abort();
  }, [historyRefresh]);

  function updateField(name, value) {
    formRef.current = { ...formRef.current, [name]: value };
    setForm(formRef.current);
    setResult(null);
    setFormError("");
  }

  function restartAssessment() {
    formRef.current = initialForm;
    setForm(initialForm);
    setStep(0);
    setResult(null);
    setFormError("");
  }

  async function submitAssessment(event) {
    event.preventDefault();
    const submittedForm = {
      ...formRef.current,
      ...Object.fromEntries(new FormData(event.currentTarget).entries()),
    };
    formRef.current = submittedForm;
    const requiredNumbers = [
      ["asking_price_available", "asking_price", "asking price"],
      ["estimated_repair_expenses_available", "estimated_repair_expenses", "repair estimate"],
    ];
    const missingNumber = requiredNumbers.find(
      ([availability, numeric]) => submittedForm[availability] === "Yes" && submittedForm[numeric].trim() === "",
    );
    if (missingNumber) {
      setFormError(`Enter a numeric ${missingNumber[2]} when its availability answer is Yes.`);
      return;
    }

    setLoading(true);
    setFormError("");
    try {
      const facts = Object.fromEntries(
        Object.entries(submittedForm)
          .filter(([key, value]) => key !== "device_type" && value !== "")
          .map(([key, value]) => [key, numericFields.has(key) ? Number(value) : value]),
      );
      const response = await fetch(`${API_URL}/assessments`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ device_type: submittedForm.device_type, facts }),
      });
      if (!response.ok) {
        const detail = await response.json().catch(() => null);
        throw new Error(apiErrorMessage(detail, "The assessment could not be completed."));
      }
      const assessment = await response.json();
      setResult(assessment);
      setHistory((current) => [
        assessment,
        ...current.filter((item) => item.assessment_id !== assessment.assessment_id),
      ].slice(0, 8));
    } catch (requestError) {
      setFormError(formatRequestError(requestError, "The assessment could not be completed"));
    } finally {
      setLoading(false);
    }
  }

  const recommendationClass = result
    ? recommendationClasses[result.recommendation] || "insufficient"
    : "";
  const recommendationMark = result
    ? recommendationMarks[result.recommendation] || "•"
    : "";
  const resultReasons = Array.isArray(result?.explanation_reasons)
    ? result.explanation_reasons
    : [];
  const relevantRules = Array.isArray(result?.relevant_rules)
    ? result.relevant_rules
    : [];

  return (
    <div className="app-shell">
      <a className="skip-link" href="#assessment">Skip to assessment</a>
      <header className="topbar">
        <a className="brand" href="#assessment" aria-label="ReBuyIQ home">
          <span className="brand-mark" aria-hidden="true">R</span>
          <span>ReBuyIQ</span>
        </a>
        <div className="topbar-actions">
          <button
            className="button button-secondary theme-toggle"
            type="button"
            aria-label="Toggle dark mode"
            aria-pressed={theme === "dark"}
            onClick={() => setTheme((current) => current === "light" ? "dark" : "light")}
          >
            <span className="theme-toggle-icon" aria-hidden="true">{theme === "dark" ? "☼" : "☾"}</span>
            <span className="theme-toggle-label">Theme: {theme === "dark" ? "Dark" : "Light"}</span>
          </button>
          <button className="button button-secondary start-over" type="button" onClick={restartAssessment}>
            Start over
          </button>
        </div>
      </header>

      <main className="main-content">
        <section className="page-intro" aria-labelledby="page-title">
          <div>
            <p className="eyebrow">USED DEVICE / RULE-BASED ASSESSMENT</p>
            <h1 id="page-title">Assess a used device</h1>
          </div>
          <p className="page-description">
            Five guided checks for safety, condition, ownership, seller trust, and value.
          </p>
        </section>

        <div className="workspace">
          <form
            id="assessment"
            className="panel assessment-form"
            onSubmit={submitAssessment}
            aria-busy={loading}
          >
            <div className="device-row">
              <div>
                <label className="field-overline" htmlFor="device-type">Device type</label>
              </div>
              {step === 0 ? (
                <select
                  id="device-type"
                  name="device_type"
                  className="device-select"
                  value={form.device_type}
                  onChange={(event) => updateField("device_type", event.target.value)}
                >
                  <option>Smartphone</option>
                  <option>Laptop</option>
                </select>
              ) : (
                <span className="device-value">{form.device_type}</span>
              )}
              {step === 0 && (
                <details className="question-help device-help">
                  <summary>Why we ask</summary>
                  <p>{questionExplanations.device_type}</p>
                </details>
              )}
            </div>

            <div className="assessment-progress">
              <div className="step-heading">
                <div>
                  <p className="step-kicker">Step {step + 1} of {groups.length}</p>
                  <h2>{group.name}</h2>
                </div>
                <span className="step-description">{group.description}</span>
              </div>
              <ol className="step-list" aria-label="Assessment steps">
                {groups.map((item, index) => (
                  <li
                    className={[
                      "step-item",
                      index === step ? "step-current" : "",
                      index < step ? "step-complete" : "",
                    ].filter(Boolean).join(" ")}
                    aria-current={index === step ? "step" : undefined}
                    key={item.name}
                  >
                    <span className="step-number">{index < step ? "✓" : index + 1}</span>
                    <span className="step-label">{stepLabels[index]}</span>
                  </li>
                ))}
              </ol>
              <div
                className="progress-track"
                role="progressbar"
                aria-label="Assessment progress"
                aria-valuemin="1"
                aria-valuemax={groups.length}
                aria-valuenow={step + 1}
                aria-valuetext={`Step ${step + 1} of ${groups.length}`}
              >
                <span style={{ width: `${progress}%` }} />
              </div>
            </div>

            <section
              className="question-section"
              aria-label={`${group.name} questions`}
              key={step}
            >
              <div className="question-list">
                {visibleFields.map(([name, label]) => {
                  const inputId = `question-${name}`;
                  const requiresNumber = (
                    (name === "asking_price" && form.asking_price_available === "Yes")
                    || (name === "estimated_repair_expenses" && form.estimated_repair_expenses_available === "Yes")
                  );
                  const missingRequiredNumber = requiresNumber && form[name].trim() === "";

                  return (
                    <div className="question" key={name}>
                      <div className="question-copy">
                        <label htmlFor={inputId}>{label}</label>
                        <details className="question-help">
                          <summary>Why we ask</summary>
                          <p>{questionExplanations[name]}</p>
                        </details>
                      </div>
                      <div className="answer-control">
                        {numericFields.has(name) ? (
                          <>
                            <input
                              id={inputId}
                              name={name}
                              type="number"
                              min="0"
                              step="0.01"
                              value={form[name]}
                              onChange={(event) => updateField(name, event.target.value)}
                              placeholder={requiresNumber ? "Enter amount" : "Optional"}
                              required={requiresNumber}
                              aria-invalid={missingRequiredNumber || undefined}
                              aria-describedby={requiresNumber ? `${inputId}-hint` : undefined}
                            />
                            {requiresNumber && (
                              <p
                                className={`field-hint${missingRequiredNumber ? " field-hint-error" : ""}`}
                                id={`${inputId}-hint`}
                              >
                                {missingRequiredNumber
                                  ? "Enter this amount to continue."
                                  : "Required for the value calculation."}
                              </p>
                            )}
                          </>
                        ) : (
                          <select
                            id={inputId}
                            name={name}
                            value={form[name]}
                            onChange={(event) => updateField(name, event.target.value)}
                          >
                            {optionsFor(name).map((option) => (
                              <option value={option} key={option}>
                                {option === "Unknown" ? "Not sure" : option}
                              </option>
                            ))}
                          </select>
                        )}
                      </div>
                    </div>
                  );
                })}
              </div>
            </section>

            <div className="form-actions">
              <button
                className="button button-secondary"
                type="button"
                onClick={() => {
                  setStep((current) => Math.max(0, current - 1));
                  setFormError("");
                }}
                disabled={step === 0}
              >
                Back
              </button>
              {step < groups.length - 1 ? (
                <button
                  className="button button-primary"
                  type="button"
                  onClick={() => {
                    setStep((current) => Math.min(groups.length - 1, current + 1));
                    setFormError("");
                  }}
                >
                  Next section
                </button>
              ) : (
                <button className="button button-primary" type="submit" disabled={loading}>
                  {loading ? "Evaluating…" : "Evaluate purchase"}
                </button>
              )}
            </div>
            <div className="form-footer">
              <button className="text-button" type="button" onClick={restartAssessment}>
                Reset answers
              </button>
              {loading && (
                <span className="loading-message" role="status">
                  <span className="loading-spinner" aria-hidden="true" />
                  Evaluating your answers…
                </span>
              )}
            </div>
            {formError && <p className="form-error" role="alert">{formError}</p>}
          </form>

          <aside className="side-column" aria-label="Assessment outcome and history">
            <section className="panel result-card" aria-labelledby="decision-heading">
              <div className="panel-heading">
                <div>
                  <p className="panel-kicker">Decision</p>
                  <h2 id="decision-heading">Recommendation</h2>
                </div>
                {result && <span className="completed-label">Assessment complete</span>}
              </div>

              {result ? (
                <div className="result-content">
                  <div className={`recommendation recommendation-${recommendationClass}`}>
                    <span className="recommendation-mark" aria-hidden="true">{recommendationMark}</span>
                    <div>
                      <p className="recommendation-label">Recommendation</p>
                      <h3 aria-live="polite">{result.recommendation}</h3>
                    </div>
                  </div>

                  <div className={`safety-note${result.safety_alert ? " safety-note-alert" : ""}`}>
                    <span className="safety-mark" aria-hidden="true">
                      {result.safety_alert ? "!" : "i"}
                    </span>
                    <div>
                      <h3>{result.safety_alert ? "Critical warning" : "Safety check"}</h3>
                      {result.safety_message && <p>{result.safety_message}</p>}
                    </div>
                  </div>

                  <div className="explanation">
                    <h3>Why this decision</h3>
                    {result.explanation && <p className="decision-summary">{result.explanation}</p>}
                    {resultReasons.length > 0 && (
                      <div className="reasons">
                        <h4>Important reasons</h4>
                        <ul className="reason-list">
                          {resultReasons.map((reason) => <li key={reason}>{reason}</li>)}
                        </ul>
                      </div>
                    )}
                    {relevantRules.length > 0 && (
                      <details className="decision-rules">
                        <summary>Rules applied <span>({relevantRules.length})</span></summary>
                        <ul className="rule-list">
                          {relevantRules.map((rule) => <li key={rule}>{rule}</li>)}
                        </ul>
                      </details>
                    )}
                  </div>
                </div>
              ) : (
                <div className="empty-state">
                  <p className="empty-kicker">Waiting for assessment</p>
                  <h3>Your recommendation will appear here.</h3>
                  <p>Complete the five steps to review the important risks and reasons.</p>
                </div>
              )}
            </section>

            <section className="panel history-card" aria-labelledby="history-heading">
              <div className="panel-heading">
                <div>
                  <p className="panel-kicker">History</p>
                  <h2 id="history-heading">Recent assessments</h2>
                </div>
                {!historyLoading && !historyError && (
                  <span className="history-count">{history.length}</span>
                )}
              </div>

              {historyLoading ? (
                <p className="history-message" role="status">Loading assessment history…</p>
              ) : historyError ? (
                <div className="history-error">
                  <p role="alert">{historyError}</p>
                  <button
                    className="text-button"
                    type="button"
                    onClick={() => setHistoryRefresh((current) => current + 1)}
                  >
                    Try again
                  </button>
                </div>
              ) : history.length === 0 ? (
                <p className="history-message">Completed assessments will appear here.</p>
              ) : (
                <ul className="history-list">
                  {history.map((item) => {
                    const itemClass = recommendationClasses[item.recommendation] || "insufficient";
                    return (
                      <li className="history-item" key={item.assessment_id}>
                        <div className="history-device">
                          <strong>{item.device_type}</strong>
                          <time dateTime={item.created_at}>
                            {new Date(item.created_at).toLocaleDateString()}
                          </time>
                        </div>
                        <span className={`history-status history-${itemClass}`}>
                          {item.recommendation}
                        </span>
                      </li>
                    );
                  })}
                </ul>
              )}
            </section>
          </aside>
        </div>
      </main>

      <footer className="app-footer">
        <span>ReBuyIQ</span>
        <span>Decision support, not a guarantee of device quality.</span>
      </footer>
    </div>
  );
}

createRoot(document.getElementById("root")).render(<StrictMode><App /></StrictMode>);
