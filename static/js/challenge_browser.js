const letters = "ABCDEFGHIJKLMNOPQRSTUVWXYZ123456789";
const randEnd = 30;

const STORY_MODE_KEYWORDS = [
  "green",
  "white",
  "peacock",
  "plum",
  "mustard",
  "crossreference",
  "finalaccusation",
];

function normalizeTitle(value) {
  return String(value || "")
    .toLowerCase()
    .normalize("NFKD")
    .replace(/[^a-z0-9]/g, "");
}

function isStoryModeChallenge(challenge) {
  const normalized = normalizeTitle(challenge.title);
  return STORY_MODE_KEYWORDS.some((keyword) => normalized.includes(keyword));
}

document.addEventListener("DOMContentLoaded", () => {
  const challengeListDiv = document.getElementById("challenge-list");
  const modalDiv = document.getElementById("modal");
  const modalTitle = document.getElementById("modal-title");
  const modalDescription = document.getElementById("modal-description");
  const closeBtn = document.getElementById("modal-close");
  const upBtn = document.getElementById("modal-up");
  const downBtn = document.getElementById("modal-down");
  const startChallengeButton = document.getElementById("start-challenge");
  let allChallenges = [];
  let storyModeChallenges = [];
  let standardChallenges = [];
  let currentChallengeId = null;
  let storyModeExpanded = false;
  let otherModeExpanded = false;

  function animateTextChange(element, newText) {
    return new Promise((resolve) => {
      if (!element) {
        console.warn("No element found to apply the effect.");
        resolve();
        return;
      }

      const originalText = element.innerText;
      let iterations = 0;
      const newLength = Math.max(originalText.length, newText.length);

      const interval = setInterval(() => {
        const newCharacters = [];

        for (let i = 0; i < newLength; i++) {
          if (iterations > i + randEnd) {
            newCharacters.push(i < newText.length ? newText[i] : "");
          } else if (iterations > i) {
            newCharacters.push(
              letters[Math.floor(Math.random() * letters.length)],
            );
          } else {
            newCharacters.push(i < originalText.length ? originalText[i] : "");
          }
        }

        element.innerText = newCharacters.join("");

        if (iterations >= newLength * 2 + randEnd) {
          clearInterval(interval);
          element.innerText = newText;
          resolve();
        }

        iterations += 1;
      }, 30);
    });
  }

  // --- Helper: render a challenge into the modal ---
  function getChallengeById(challengeId) {
    return allChallenges.find((challenge) => challenge.id === challengeId) || null;
  }

  function showChallenge(challengeId) {
    currentChallengeId = challengeId;
    const challengeData = getChallengeById(challengeId);
    if (!challengeData) {
      return;
    }

    document.getElementById("modal-title").textContent = challengeData.title;
    document.getElementById("modal-points").textContent = `${challengeData.points} points`;

    const difficultyEl = document.getElementById("modal-difficulty");
    difficultyEl.textContent = challengeData.difficulty;

    // Reset difficulty classes
    difficultyEl.className = "challenge-difficulty";

    // Apply color class based on difficulty
    switch (challengeData.difficulty.toLowerCase()) {
      case "very easy":
        difficultyEl.classList.add("difficulty-veryeasy");
        break;
      case "easy":
        difficultyEl.classList.add("difficulty-easy");
        break;
      case "medium":
        difficultyEl.classList.add("difficulty-medium");
        break;
      case "hard":
        difficultyEl.classList.add("difficulty-hard");
        break;
      case "impossible":
        difficultyEl.classList.add("difficulty-veryhard");
        break;
    }

    const lockNotice = challengeData.locked && challengeData.unlock_message
      ? `<div class="question-instructions"><strong>Locked:</strong> ${challengeData.unlock_message}</div>`
      : "";

    modalDescription.innerHTML = `${challengeData.description}${lockNotice}`;

    if (startChallengeButton) {
      startChallengeButton.disabled = !!challengeData.locked;
      startChallengeButton.textContent = challengeData.locked ? "SECTION LOCKED" : "START CHALLENGE";
      startChallengeButton.title = challengeData.locked
        ? (challengeData.unlock_message || "Complete the prerequisite section first.")
        : "";
    }

    // Enhance code blocks with copy buttons
    modalDescription.querySelectorAll("code").forEach((codeBlock) => {
      const button = document.createElement("button");
      button.className = "code-copy-btn";
      button.textContent = "Copy";

      codeBlock.style.position = "relative";
      codeBlock.appendChild(button);

      button.addEventListener("click", () => {
        const text = codeBlock.textContent;
        navigator.clipboard.writeText(text).then(() => {
          button.textContent = "Copied!";
          setTimeout(() => (button.textContent = "Copy"), 1500);
        });
      });
    });

    modalDiv.style.display = "flex";
  }

  function statusText(challenge) {
    if (challenge.locked) {
      return "Locked";
    }
    return challenge.solved ? "Solved" : "Unsolved";
  }

  function challengeRowMarkup(challenge) {
    return `
      <div class="challenge-status" data-challenge-id="${challenge.id}">
        <div class="challenge-name">${challenge.title}</div>
        <div class="challenge-unsolved" id="challenge-status-challenge-${challenge.id}">${statusText(challenge)}</div>
      </div>
    `;
  }

  function renderChallengeSections() {
    const storyRows = storyModeChallenges.map(challengeRowMarkup).join("");
    const standardRows = standardChallenges.map(challengeRowMarkup).join("");
    const storyCount = storyModeChallenges.length;
    const standardCount = standardChallenges.length;

    challengeListDiv.innerHTML = `
      <section class="challenge-section story-mode-section">
        <h2 class="section-title">STORY MODE</h2>
        <button id="story-mode-entry" class="story-mode-entry ${storyModeExpanded ? "is-open" : ""}" type="button">
          <span class="story-mode-entry-title">MURDER MYSTERY</span>
          <span class="story-mode-entry-subtitle">${storyCount} sections • click to ${storyModeExpanded ? "hide" : "open"}</span>
        </button>
        <div id="story-mode-list" class="story-mode-list ${storyModeExpanded ? "is-open" : ""}">
          ${storyRows || '<div class="challenge-empty">No story mode challenges found.</div>'}
        </div>
      </section>
      <section class="challenge-section standard-section">
        <h2 class="section-title">OTHER CHALLENGES</h2>
        <button id="other-mode-entry" class="other-mode-entry ${otherModeExpanded ? "is-open" : ""}" type="button">
          <span class="story-mode-entry-title">OTHER CHALLENGES</span>
          <span class="story-mode-entry-subtitle">${standardCount} sections • click to ${otherModeExpanded ? "hide" : "open"}</span>
        </button>
        <div id="other-mode-list" class="standard-list ${otherModeExpanded ? "is-open" : ""}">
          ${standardRows || '<div class="challenge-empty">No standard challenges found.</div>'}
        </div>
      </section>
    `;

    const storyModeEntry = document.getElementById("story-mode-entry");
    if (storyModeEntry) {
      storyModeEntry.addEventListener("click", () => {
        const nextState = !storyModeExpanded;
        storyModeExpanded = nextState;
        if (nextState) {
          otherModeExpanded = false;
        }
        renderChallengeSections();
      });
    }

    const otherModeEntry = document.getElementById("other-mode-entry");
    if (otherModeEntry) {
      otherModeEntry.addEventListener("click", () => {
        const nextState = !otherModeExpanded;
        otherModeExpanded = nextState;
        if (nextState) {
          storyModeExpanded = false;
        }
        renderChallengeSections();
      });
    }

    document.querySelectorAll(".challenge-status").forEach((el) => {
      el.addEventListener("click", () => {
        const challengeId = parseInt(el.dataset.challengeId, 10);
        showChallenge(challengeId);
      });
    });
  }

  // --- Fetch challenges from API ---
  fetch("/api/challenges/")
    .then((response) => response.json())
    .then((data) => {
      allChallenges = data;
      storyModeChallenges = allChallenges.filter(isStoryModeChallenge);
      standardChallenges = allChallenges.filter((challenge) => !isStoryModeChallenge(challenge));
      renderChallengeSections();
    })
    .catch((error) => console.error("Error loading challenges:", error));

  // --- Footer Buttons ---
  upBtn.addEventListener("click", () => {
    if (!allChallenges.length || currentChallengeId === null) {
      return;
    }

    const currentIndex = allChallenges.findIndex((challenge) => challenge.id === currentChallengeId);
    if (currentIndex < 0) {
      return;
    }

    const newIndex = currentIndex > 0 ? currentIndex - 1 : allChallenges.length - 1;
    showChallenge(allChallenges[newIndex].id);
  });

  downBtn.addEventListener("click", () => {
    if (!allChallenges.length || currentChallengeId === null) {
      return;
    }

    const currentIndex = allChallenges.findIndex((challenge) => challenge.id === currentChallengeId);
    if (currentIndex < 0) {
      return;
    }

    const newIndex = currentIndex < allChallenges.length - 1 ? currentIndex + 1 : 0;
    showChallenge(allChallenges[newIndex].id);
  });

  closeBtn.addEventListener("click", () => {
    modalDiv.style.display = "none";
  });

  // --- Start Challenge Button ---
  if (startChallengeButton) {
    startChallengeButton.addEventListener("click", () => {
      if (allChallenges.length === 0) {
        alert("Challenges not loaded yet. Please wait a moment and try again.");
        return;
      }

      if (currentChallengeId === null) {
        alert("Select a challenge first.");
        return;
      }

      const selectedChallenge = getChallengeById(currentChallengeId);
      if (!selectedChallenge) {
        alert("Invalid challenge selected.");
        return;
      }

      if (selectedChallenge.locked) {
        alert(selectedChallenge.unlock_message || "This section is locked. Complete the prerequisite section first.");
        return;
      }

      // Redirect to challenge-specific questions page
      window.location.href = `/challenge/${selectedChallenge.id}/questions`;
    });
  } else {
    console.error("Start challenge button not found");
  }

  async function updateData() {
    const challengeResponse = await fetch("/api/challenges/");
    const challengeData = await challengeResponse.json();

    allChallenges = challengeData;
    storyModeChallenges = allChallenges.filter(isStoryModeChallenge);
    standardChallenges = allChallenges.filter((challenge) => !isStoryModeChallenge(challenge));
    renderChallengeSections();

    challengeData.forEach((challenge) => {
      const element = document.getElementById(
        `challenge-status-challenge-${challenge.id}`,
      );

      if (!element) return; // prevent crash

      const state = challenge.solved ? "Solved" : "Unsolved";
      const displayState = challenge.locked ? "Locked" : state;

      if (element.innerHTML !== displayState) {
        animateTextChange(element, displayState);
      }
    });
  }

  setInterval(updateData, 5000);
});
