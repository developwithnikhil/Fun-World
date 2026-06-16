const themeBtn = document.getElementById("themeBtn");

themeBtn.addEventListener("click", () => {
    document.body.classList.toggle("dark");

    if (document.body.classList.contains("dark")) {
        themeBtn.innerHTML = "☀️ Light Mode";
    } else {
        themeBtn.innerHTML = "🌙 Dark Mode";
    }
});

// LEADERBOARD LOGIC
const leaderboardBody = document.getElementById("leaderboard-body");
const tabButtons = document.querySelectorAll(".tab-btn");
let activeGame = "flappy";

async function fetchLeaderboard(game) {
    leaderboardBody.innerHTML = `<tr><td colspan="4" class="empty-state">Loading scores...</td></tr>`;
    try {
        // We will hit our FastAPI endpoint
        const response = await fetch(`/api/scores?game=${game}&limit=10`);
        if (!response.ok) throw new Error("Failed to fetch");
        const scores = await response.json();
        
        renderLeaderboard(scores);
    } catch (err) {
        console.error(err);
        leaderboardBody.innerHTML = `<tr><td colspan="4" class="empty-state">Could not load scores. Make sure the server is running!</td></tr>`;
    }
}

function renderLeaderboard(scores) {
    if (!scores || scores.length === 0) {
        leaderboardBody.innerHTML = `<tr><td colspan="4" class="empty-state">No high scores yet. Be the first!</td></tr>`;
        return;
    }

    leaderboardBody.innerHTML = scores.map((item, index) => {
        const rank = index + 1;
        let rankHtml = rank;
        if (rank <= 3) {
            rankHtml = `<span class="rank-badge rank-${rank}">${rank === 1 ? '🥇' : rank === 2 ? '🥈' : '🥉'}</span>`;
        } else {
            rankHtml = `<span style="padding-left: 10px;">${rank}</span>`;
        }

        // Format date
        let dateStr = "N/A";
        if (item.created_at) {
            try {
                // SQLite timestamps are UTC. If it has a space instead of 'T', replace it
                const normalizedDate = item.created_at.replace(" ", "T");
                const date = new Date(normalizedDate + "Z");
                dateStr = date.toLocaleDateString(undefined, {
                    month: 'short',
                    day: 'numeric',
                    hour: '2-digit',
                    minute: '2-digit'
                });
            } catch (e) {
                dateStr = item.created_at;
            }
        }

        return `
            <tr>
                <td>${rankHtml}</td>
                <td style="font-weight: 600;">${escapeHtml(item.player)}</td>
                <td style="font-weight: bold; color: var(--primary);">${Math.floor(item.score)}</td>
                <td style="color: var(--secondary); font-size: 13px;">${dateStr}</td>
            </tr>
        `;
    }).join("");
}

function escapeHtml(text) {
    const map = {
        '&': '&amp;',
        '<': '&lt;',
        '>': '&gt;',
        '"': '&quot;',
        "'": '&#039;'
    };
    return text.replace(/[&<>"']/g, m => map[m]);
}

// Attach event listeners to tab buttons
tabButtons.forEach(btn => {
    btn.addEventListener("click", () => {
        tabButtons.forEach(b => b.classList.remove("active"));
        btn.classList.add("active");
        activeGame = btn.dataset.game;
        fetchLeaderboard(activeGame);
    });
});

// Initial load
fetchLeaderboard(activeGame);