const form = document.getElementById("convert-form");
const amountInput = document.getElementById("amount");
const fromSelect = document.getElementById("from-currency");
const toSelect = document.getElementById("to-currency");
const swapBtn = document.getElementById("swap-currencies");
const submitBtn = document.getElementById("submit-btn");
const errorEl = document.getElementById("error");
const resultSection = document.getElementById("result");
const resultAmountEl = document.getElementById("result-amount");
const resultRateEl = document.getElementById("result-rate");

function fillSelect(select, currencies, selected) {
  select.replaceChildren();
  for (const code of currencies) {
    const opt = document.createElement("option");
    opt.value = code;
    opt.textContent = code;
    if (code === selected) {
      opt.selected = true;
    }
    select.appendChild(opt);
  }
}

function showError(message) {
  errorEl.textContent = message;
  errorEl.hidden = !message;
}

function hideResult() {
  resultSection.hidden = true;
}

function showResult(data) {
  resultAmountEl.textContent = `${data.amount} ${data.from} = ${data.result} ${data.to}`;
  resultRateEl.textContent = `Rate: 1 ${data.from} = ${data.rate} ${data.to}`;
  resultSection.hidden = false;
}

async function loadCurrencies() {
  const res = await fetch("/currencies");
  if (!res.ok) {
    throw new Error("Could not load currencies");
  }
  const { currencies } = await res.json();
  fillSelect(fromSelect, currencies, "USD");
  fillSelect(toSelect, currencies, "EUR");
}

swapBtn.addEventListener("click", () => {
  const from = fromSelect.value;
  fromSelect.value = toSelect.value;
  toSelect.value = from;
});

form.addEventListener("submit", async (event) => {
  event.preventDefault();
  showError("");
  hideResult();

  const amount = parseFloat(amountInput.value);
  if (Number.isNaN(amount)) {
    showError("Please enter a valid amount.");
    return;
  }

  submitBtn.disabled = true;
  try {
    const res = await fetch("/convert", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        amount,
        from: fromSelect.value,
        to: toSelect.value,
      }),
    });
    const data = await res.json();
    if (!res.ok) {
      showError(data.error || "Conversion failed");
      return;
    }
    showResult(data);
  } catch {
    showError("Network error. Is the server running?");
  } finally {
    submitBtn.disabled = false;
  }
});

loadCurrencies().catch(() => {
  showError("Could not load currencies from the server.");
});