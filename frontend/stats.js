const fields = {
  apiUrl: document.querySelector("#api-url"),
  seed: document.querySelector("#seed"),
  difficulty: document.querySelector("#difficulty"),
  maxNonce: document.querySelector("#max-nonce"),
  status: document.querySelector("#api-status"),
  optimize: document.querySelector("#optimize"),
  mine: document.querySelector("#mine"),
  ducoUsername: document.querySelector("#duco-username"),
  ducoDifficulty: document.querySelector("#duco-difficulty"),
  ducoKey: document.querySelector("#duco-key"),
  ducoMine: document.querySelector("#duco-mine"),
  log: document.querySelector("#log"),
};

const values = {
  windowStart: document.querySelector("#window-start"),
  windowEnd: document.querySelector("#window-end"),
  windowConfidence: document.querySelector("#window-confidence"),
  windowMethod: document.querySelector("#window-method"),
  solved: document.querySelector("#solved"),
  nonce: document.querySelector("#nonce"),
  attempts: document.querySelector("#attempts"),
  hashRate: document.querySelector("#hash-rate"),
  ducoAccepted: document.querySelector("#duco-accepted"),
  ducoPool: document.querySelector("#duco-pool"),
  ducoNonce: document.querySelector("#duco-nonce"),
  ducoHashRate: document.querySelector("#duco-hash-rate"),
  ducoFeedback: document.querySelector("#duco-feedback"),
};

const previousSolutions = [];

function payload() {
  return {
    seed: fields.seed.value.trim() || "quantummine-pi",
    difficulty: Number(fields.difficulty.value),
    max_nonce: Number(fields.maxNonce.value),
    previous_solutions: previousSolutions,
  };
}

function log(message, data) {
  const time = new Date().toLocaleTimeString();
  const detail = data ? `\n${JSON.stringify(data, null, 2)}` : "";
  fields.log.textContent = `[${time}] ${message}${detail}\n\n${fields.log.textContent}`;
}

async function post(path, body) {
  const response = await fetch(`${fields.apiUrl.value}${path}`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(body),
  });

  if (!response.ok) {
    let detail = `${response.status} ${response.statusText}`;
    try {
      const errorBody = await response.json();
      detail = errorBody.detail || detail;
    } catch {
      // Keep the HTTP status if the server did not return JSON.
    }
    throw new Error(detail);
  }

  return response.json();
}

async function checkApi() {
  try {
    const response = await fetch(`${fields.apiUrl.value}/health`);
    if (!response.ok) throw new Error("API unavailable");
    fields.status.textContent = "API online";
    fields.status.classList.add("ok");
  } catch {
    fields.status.textContent = "API offline";
    fields.status.classList.remove("ok");
  }
}

async function optimize() {
  fields.optimize.disabled = true;
  try {
    const data = await post("/optimize", payload());
    values.windowStart.textContent = data.start;
    values.windowEnd.textContent = data.end;
    values.windowConfidence.textContent = data.confidence;
    values.windowMethod.textContent = data.method;
    log("Optimized nonce window", data);
    return data;
  } catch (error) {
    log(`Optimize failed: ${error.message}`);
    return null;
  } finally {
    fields.optimize.disabled = false;
  }
}

async function mine() {
  fields.mine.disabled = true;
  try {
    const data = await post("/mine", payload());
    values.solved.textContent = data.solved ? "yes" : "no";
    values.nonce.textContent = data.nonce ?? "-";
    values.attempts.textContent = data.attempts;
    values.hashRate.textContent = `${data.hash_rate} H/s`;

    if (data.nonce !== null && data.nonce !== undefined) {
      previousSolutions.push(data.nonce);
    }

    log("Mined optimized range", data);
  } catch (error) {
    log(`Mine failed: ${error.message}`);
  } finally {
    fields.mine.disabled = false;
  }
}

async function mineDucoShare() {
  const username = fields.ducoUsername.value.trim();
  if (!username) {
    log("DUCO username is required before live mining");
    fields.ducoUsername.focus();
    return;
  }

  fields.ducoMine.disabled = true;
  try {
    const data = await post("/duco/mine-once", {
      username,
      start_diff: fields.ducoDifficulty.value,
      mining_key: fields.ducoKey.value.trim() || null,
      identifier: "QuantumMine-Pi",
    });

    values.ducoAccepted.textContent = data.accepted ? "yes" : "no";
    values.ducoPool.textContent = `${data.pool} (${data.pool_ip}:${data.pool_port})`;
    values.ducoNonce.textContent = data.nonce;
    values.ducoHashRate.textContent = `${data.hash_rate} H/s`;
    values.ducoFeedback.textContent = data.feedback;
    log("Submitted one live DUCO share", data);
  } catch (error) {
    log(`Live DUCO mining failed: ${error.message}`);
  } finally {
    fields.ducoMine.disabled = false;
  }
}

fields.optimize.addEventListener("click", optimize);
fields.mine.addEventListener("click", mine);
fields.ducoMine.addEventListener("click", mineDucoShare);
fields.apiUrl.addEventListener("change", checkApi);

checkApi();
