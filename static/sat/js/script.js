// =========================================
// Clean, Optimized, Full Script
// =========================================
// Global UI State
const state = {
    currentQuestionIndex: 0,
    timerInterval: null,
    timeRemaining: 180,
};

// =========================================
// MAIN INITIALIZER
// =========================================
document.addEventListener('DOMContentLoaded', () => {

    setupTabs();
    setupProfileForm();
    setupProfileImagePreview();
    setupModalClose();

    // Draw chart (only if canvas exists)
    if (document.getElementById('progressChart')) {
        drawChart();
    }

    // Start timer if timerDisplay exists
    const timerElement = document.getElementById('timerDisplay');
    if (timerElement) {
        const backendTime = parseInt(timerElement.dataset.seconds);
        if (!isNaN(backendTime)) {
            state.timeRemaining = backendTime;
            startTimer();
        }
    }
});

// =========================================
// TABS
// =========================================
function setupTabs() {
    const buttons = document.querySelectorAll('.tab-button');
    buttons.forEach(btn => {
        btn.addEventListener('click', () => {
            buttons.forEach(b => b.classList.remove('active'));
            btn.classList.add('active');

            const tabName = btn.getAttribute('data-tab');
            document.querySelectorAll('.tab-content').forEach(c => c.classList.remove('active'));

            const tab = document.getElementById(tabName);
            if (tab) tab.classList.add('active');
        });
    });
}

// =========================================
// TIMER
// =========================================
function startTimer() {
    if (state.timerInterval) clearInterval(state.timerInterval);

    updateTimer(); // initial display

    state.timerInterval = setInterval(() => {
        state.timeRemaining--;
        updateTimer();

        if (state.timeRemaining <= 0) {
            clearInterval(state.timerInterval);
            alert("Time is up!");
            const form = document.querySelector("form");
            if (form) form.submit();
        }
    }, 1000);
}
if (state.timeRemaining <= 0) {
    clearInterval(state.timerInterval);
    alert("Time is up!");

    const form = document.querySelector("form");
    if (form) {

        // Barcha savollarni olish
        const questionItems = document.querySelectorAll(".question-item");
        questionItems.forEach(q => {
            const qid = q.dataset.questionId;
            const selected = q.querySelector(`input[name="answer_${qid}"]:checked`);
            if (!selected) {
                // Agar javob tanlanmagan bo'lsa, hidden input qo'shamiz
                let hiddenInput = document.createElement("input");
                hiddenInput.type = "hidden";
                hiddenInput.name = `answer_${qid}`;
                hiddenInput.value = "None"; // tanlanmagan javob uchun
                form.appendChild(hiddenInput);
            }
        });

        form.submit();
    }
}

document.addEventListener('DOMContentLoaded', () => {
    setupTabs();
    setupProfileForm();
    setupProfileImagePreview();
    setupModalClose();

    // Draw chart
    if (document.getElementById('progressChart')) drawChart();

    // Timer
    const timerElement = document.getElementById('timerDisplay');
    const durationInput = document.getElementById('durationInput');

    if (timerElement && durationInput) {
        const backendTime = parseInt(timerElement.dataset.seconds);
        if (!isNaN(backendTime)) {
            state.timeRemaining = backendTime;
            state.totalDuration = backendTime; // ✅ totalDuration
            updateTimer(); // initial display
            startTimer();
        }
    }
});

function updateTimer() {
    const display = document.getElementById('timerDisplay');
    const durationInput = document.getElementById('durationInput');
    if (!display || !durationInput) return;

    const hours = Math.floor(state.timeRemaining / 3600);
    const minutes = Math.floor((state.timeRemaining % 3600) / 60);
    const seconds = state.timeRemaining % 60;

    display.textContent =
        `${String(hours).padStart(2,'0')}:` +
        `${String(minutes).padStart(2,'0')}:` +
        `${String(seconds).padStart(2,'0')}`;

    durationInput.value = state.totalDuration - state.timeRemaining;
}


// =========================================
// PRIVATE TEST MODAL
// =========================================
function openPasswordModal() {
    const modal = document.getElementById('passwordModal');
    if (modal) modal.classList.remove('hidden');
}

function closePasswordModal() {
    const modal = document.getElementById('passwordModal');
    if (modal) modal.classList.add('hidden');

    const input = document.getElementById('testPassword');
    if (input) input.value = '';
}

function setupModalClose() {
    window.addEventListener('click', (e) => {
        const modal = document.getElementById('passwordModal');
        if (modal && e.target === modal) closePasswordModal();
    });
}

// =========================================
// CHART
// =========================================
function drawChart() {
    const canvas = document.getElementById('progressChart');
    if (!canvas) return;

    const ctx = canvas.getContext('2d');
    const width = canvas.offsetWidth;
    const height = canvas.offsetHeight;

    canvas.width = width;
    canvas.height = height;

    const data = [65, 72, 78, 85, 82, 88, 92, 90];
    const labels = ['Week 1', 'Week 2', 'Week 3', 'Week 4', 'Week 5', 'Week 6', 'Week 7', 'Week 8'];

    const padding = 40;
    const chartWidth = width - padding * 2;
    const chartHeight = height - padding * 2;

    // Grid lines
    ctx.strokeStyle = 'rgba(148, 163, 184, 0.1)';
    for (let i = 0; i <= 5; i++) {
        const y = padding + (chartHeight / 5) * i;
        ctx.beginPath();
        ctx.moveTo(padding, y);
        ctx.lineTo(width - padding, y);
        ctx.stroke();
    }

    // Axes
    ctx.strokeStyle = 'rgba(148, 163, 184, 0.3)';
    ctx.beginPath();
    ctx.moveTo(padding, padding);
    ctx.lineTo(padding, height - padding);
    ctx.lineTo(width - padding, height - padding);
    ctx.stroke();

    // Chart line
    ctx.strokeStyle = 'rgb(99, 102, 241)';
    ctx.beginPath();
    data.forEach((v, i) => {
        const x = padding + (i / (data.length - 1)) * chartWidth;
        const y = height - padding - (v / 100) * chartHeight;
        i === 0 ? ctx.moveTo(x, y) : ctx.lineTo(x, y);
    });
    ctx.stroke();

    // Points
    ctx.fillStyle = 'rgb(99, 102, 241)';
    data.forEach((v, i) => {
        const x = padding + (i / (data.length - 1)) * chartWidth;
        const y = height - padding - (v / 100) * chartHeight;
        ctx.beginPath();
        ctx.arc(x, y, 5, 0, Math.PI * 2);
        ctx.fill();
    });

    // Labels
    ctx.fillStyle = 'rgba(226, 232, 240, 0.7)';
    ctx.font = '12px sans-serif';
    ctx.textAlign = 'center';
    labels.forEach((label, i) => {
        const x = padding + (i / (data.length - 1)) * chartWidth;
        ctx.fillText(label, x, height - padding + 20);
    });
}

// =========================================
// PROFILE FORM AJAX SUBMIT
// =========================================
function setupProfileForm() {
    const form = document.getElementById('profileForm');
    if (!form) return;

    form.addEventListener('submit', function (e) {
        e.preventDefault();

        const formData = new FormData(form);

        fetch(form.action, {
            method: 'POST',
            body: formData,
            headers: {
                'X-CSRFToken': document.querySelector('[name=csrfmiddlewaretoken]').value
            }
        })
        .then(res => res.json())
        .then(data => {
            alert(data.success ? "Profile updated successfully!" : "Something went wrong.");
        })
        .catch(err => {
            console.error(err);
            alert("Error updating profile.");
        });
    });
}

// =========================================
// PROFILE IMAGE PREVIEW
// =========================================
function setupProfileImagePreview() {
    const container = document.getElementById('profileImageContainer');
    const input = document.getElementById('profileImage');
    const preview = document.getElementById('profileImagePreview');

    if (!container || !input || !preview) return;

    container.addEventListener('click', () => input.click());

    input.addEventListener('change', () => {
        const file = input.files[0];
        if (!file) return;

        const reader = new FileReader();
        reader.onload = e => preview.src = e.target.result;
        reader.readAsDataURL(file);
    });
}
let currentPrivateTestId = null;

function handlePrivateTestClick(element) {
    currentPrivateTestId = element.dataset.testId;
    openPasswordModal();
}

function verifyTestPassword() {
    const passwordInput = document.getElementById('testPassword');
    if (!passwordInput || !currentPrivateTestId) return;

    const password = passwordInput.value;
    if (!password) {
        alert("Please enter the password.");
        return;
    }

    fetch(`/tests/${currentPrivateTestId}/verify-password/`, {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json',
            'X-CSRFToken': document.querySelector('[name=csrfmiddlewaretoken]').value
        },
        body: JSON.stringify({ password: password })
    })
    .then(res => res.json())
    .then(data => {
        if (data.success) {
            window.location.href = data.redirect_url;
        } else {
            alert("Incorrect password.");
        }
    })
    .catch(err => {
        console.error(err);
        alert("Error verifying password.");
    });
}
