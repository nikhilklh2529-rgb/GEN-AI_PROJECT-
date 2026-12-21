const byId = id => document.getElementById(id);
const question = byId("question");
const samples = [
  "The Wi-Fi is not working in my hostel room.",
  "What are the mess timings?",
  "My room fan is broken.",
  "How do I request leave?"
];

async function api(url, data) {
  const response = await fetch(url, data ? {
    method: "POST",
    headers: {"Content-Type": "application/json"},
    body: JSON.stringify(data)
  } : {});
  const result = await response.json();
  if (!response.ok) throw new Error(result.error || "Request failed.");
  return result;
}

document.querySelectorAll(".topics button").forEach((button, index) => {
  button.onclick = () => {
    question.value = samples[index];
    byId("ask").requestSubmit();
  };
});

question.oninput = () => { byId("response").hidden = true; };
byId("ask").onsubmit = async event => {
  event.preventDefault();
  byId("error").textContent = "";
  byId("response").hidden = true;
  const text = question.value;
  try {
    const reply = await api("/api/ask", {question: text});
    if (text !== question.value) return;
    byId("source").textContent = "SAMPLE FAQ / " + reply.category;
    byId("answer").textContent = reply.answer;
    byId("category").value = reply.category;
    byId("response").hidden = false;
    byId("response").scrollIntoView({block: "nearest"});
  } catch (error) { byId("error").textContent = error.message; }
};

function showTicket(data, notice) {
  byId("notice").textContent = notice;
  byId("ticket").textContent = data ? data.code + " · " + data.status : "";
  byId("team").textContent = data ? data.category + " / " + data.team : "";
  byId("result").hidden = false;
  byId("result").scrollIntoView({block: "nearest"});
}

byId("report").onsubmit = async event => {
  event.preventDefault();
  const button = byId("report").querySelector("button");
  button.disabled = true;
  try {
    const data = await api("/api/tickets", {
      description: question.value, location: byId("location").value, category: byId("category").value
    });
    byId("code").value = data.code;
    byId("response").hidden = true;
    byId("location").value = question.value = "";
    showTicket(data, "COMPLAINT REGISTERED");
  } catch (error) { byId("error").textContent = error.message; }
  finally { button.disabled = false; }
};

byId("track").onsubmit = async event => {
  event.preventDefault();
  try {
    const code = byId("code").value.trim();
    if (!/^CD[0-9]{3,12}$/i.test(code)) throw new Error("Enter an ID such as CD101.");
    showTicket(await api("/api/tickets/" + code), "TICKET STATUS");
  } catch (error) { showTicket(null, error.message); }
};
