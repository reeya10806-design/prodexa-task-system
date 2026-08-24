// ================= INIT =================
document.addEventListener("DOMContentLoaded", () => {

    // ================= FADE-IN ANIMATION =================
    const elements = document.querySelectorAll(".stat-card, .task-card");

    elements.forEach((el, index) => {
        el.classList.add("fade-in");
        el.style.animationDelay = (index * 0.05) + "s";
    });

    // ================= TASK COMPLETE ANIMATION =================
    document.querySelectorAll(".check-btn").forEach(btn => {

        btn.addEventListener("click", (e) => {

            // Add visual feedback instantly
            btn.classList.add("done");

            const card = btn.closest(".task-card");
            if (card) {
                card.classList.add("task-complete");
            }

            // IMPORTANT:
            // Do NOT prevent default → let form submit normally
        });

    });

    // ================= BUTTON PRESS EFFECT =================
    document.querySelectorAll("button").forEach(btn => {
        btn.addEventListener("mousedown", () => {
            btn.style.transform = "scale(0.96)";
        });

        btn.addEventListener("mouseup", () => {
            btn.style.transform = "scale(1)";
        });

        btn.addEventListener("mouseleave", () => {
            btn.style.transform = "scale(1)";
        });
    });

});