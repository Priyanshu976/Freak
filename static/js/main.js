document.addEventListener("DOMContentLoaded", () => {
  console.log("Policy Pulse AI UI Loaded");
});

document.addEventListener("DOMContentLoaded", () => {

  const counters = document.querySelectorAll(".count");

  counters.forEach(counter => {
    const target = +counter.getAttribute("data-target");
    let current = 0;
    const increment = target / 50;

    const updateCounter = () => {
      if (current < target) {
        current += increment;
        counter.innerText = Math.ceil(current);
        setTimeout(updateCounter, 30);
      } else {
        counter.innerText = target;
      }
    };

    updateCounter();
  });

});

function openPanel(policyId) {
  fetch(`/policy-analysis/${policyId}`)
    .then(res => res.json())
    .then(data => {
      const panel = document.getElementById("sidePanel");
      const content = document.getElementById("panelContent");

      content.innerHTML = `
        <h2>${data.title}</h2>
        <p><strong>Date:</strong> ${data.date}</p>
        <p><strong>Sentiment:</strong> ${data.sentiment}</p>
        <p><strong>Impact Area:</strong> ${data.impact}</p>
        <p><strong>Keywords:</strong> ${data.keywords}</p>
        <hr>
        <p>${data.summary}</p>
      `;

      panel.classList.add("open");
    });
}

function closePanel() {
  document.getElementById("sidePanel").classList.remove("open");
}

function openPanel(policyId) {
  fetch(`/policy-analysis/${policyId}`)
    .then(res => res.json())
    .then(data => {

      document.getElementById("policyTitle").innerText = data.title;
      document.getElementById("analysisText").innerHTML = data.analysis;

      document.getElementById("sidePanel").classList.add("open");

      // Example sentiment chart (demo logic)
      new Chart(document.getElementById("sentimentChart"), {
        type: "pie",
        data: {
          labels: ["Positive", "Neutral", "Negative"],
          datasets: [{
            data: [60, 25, 15],
            backgroundColor: ["#00eaff", "#ffc107", "#ff5252"]
          }]
        }
      });

      new Chart(document.getElementById("impactChart"), {
        type: "bar",
        data: {
          labels: ["Education", "Healthcare", "Economy", "Employment"],
          datasets: [{
            data: [4, 3, 5, 2],
            backgroundColor: "#00eaff"
          }]
        }
      });
    });
}
