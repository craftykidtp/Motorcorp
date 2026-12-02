document.addEventListener("DOMContentLoaded", function () {
    const CONSENT_COOKIE = "motorcorp_optional_cookie_consent";
    const BOOKING_KEY = "motorcorpBookingCount";
    const SESSION_START_KEY = "motorcorpSessionStartedAt";
    const THEME_KEY = "motorcorpTheme";
    const consentPanel = document.getElementById("cookieConsent");
    const statusMessage = document.getElementById("cookieStatus");
    const acceptButton = document.getElementById("acceptCookies");
    const rejectButton = document.getElementById("rejectCookies");
    const settingsButton = document.getElementById("openCookieSettings");
    const themeToggle = document.getElementById("themeToggle");

    function readCookie(name) {
        const prefix = name + "=";
        const item = document.cookie.split(";").map(part => part.trim()).find(part => part.startsWith(prefix));
        return item ? decodeURIComponent(item.substring(prefix.length)) : null;
    }
    function hasOptionalConsent() { return readCookie(CONSENT_COOKIE) === "accepted"; }
    function writeConsentCookie(value) {
        document.cookie = CONSENT_COOKIE + "=" + encodeURIComponent(value) + "; Max-Age=15552000; Path=/; SameSite=Lax";
    }
    function deleteConsentCookie() {
        document.cookie = CONSENT_COOKIE + "=; Max-Age=0; Path=/; SameSite=Lax";
    }
    function updateCookieStatus(message) { if (statusMessage) statusMessage.textContent = message || ""; }
    function showConsent() { if (consentPanel) { consentPanel.hidden = false; if (acceptButton) acceptButton.focus(); } }
    function hideConsent() { if (consentPanel) consentPanel.hidden = true; }
    function clearOptionalSessionData() {
        try {
            sessionStorage.removeItem(BOOKING_KEY);
            sessionStorage.removeItem(SESSION_START_KEY);
            sessionStorage.removeItem(THEME_KEY);
        } catch (error) { /* Browser storage may be disabled. */ }
    }
    function initializeOptionalSession() {
        if (!hasOptionalConsent()) return false;
        try {
            if (sessionStorage.getItem(SESSION_START_KEY) === null) sessionStorage.setItem(SESSION_START_KEY, new Date().toISOString());
            if (sessionStorage.getItem(BOOKING_KEY) === null) sessionStorage.setItem(BOOKING_KEY, "0");
            if (sessionStorage.getItem(THEME_KEY) === null) sessionStorage.setItem(THEME_KEY, "light");
            return true;
        } catch (error) {
            updateCookieStatus("Browser session storage is unavailable. The site will still work.");
            return false;
        }
    }

    // Theme toggle. The choice is kept in sessionStorage only after consent.
    let currentTheme = "light";
    if (hasOptionalConsent()) {
        initializeOptionalSession();
        try { currentTheme = sessionStorage.getItem(THEME_KEY) || "light"; } catch (error) {}
    }
    function applyTheme(theme) {
        currentTheme = theme;
        document.body.dataset.theme = theme;
        if (themeToggle) {
            themeToggle.setAttribute("aria-pressed", theme === "night" ? "true" : "false");
            themeToggle.textContent = theme === "night" ? "☀ Light theme" : "◐ Dark theme";
        }
    }
    applyTheme(currentTheme);
    if (themeToggle) themeToggle.addEventListener("click", function () {
        const nextTheme = currentTheme === "night" ? "light" : "night";
        applyTheme(nextTheme);
        if (hasOptionalConsent()) {
            try { sessionStorage.setItem(THEME_KEY, nextTheme); } catch (error) {}
        }
    });

    if (hasOptionalConsent()) {
        hideConsent();
        initializeOptionalSession();
        updateCookieStatus("Optional session storage is enabled for this browser session.");
    } else {
        showConsent();
    }
    if (acceptButton) acceptButton.addEventListener("click", function () {
        writeConsentCookie("accepted");
        initializeOptionalSession();
        hideConsent();
        updateCookieStatus("Permission saved. Optional session storage is enabled.");
        refreshBookingCounter();
    });
    if (rejectButton) rejectButton.addEventListener("click", function () {
        clearOptionalSessionData();
        deleteConsentCookie();
        applyTheme("light");
        hideConsent();
        updateCookieStatus("Optional storage rejected. No optional session information will be stored.");
        refreshBookingCounter();
    });
    if (settingsButton) settingsButton.addEventListener("click", function () {
        deleteConsentCookie();
        clearOptionalSessionData();
        showConsent();
        updateCookieStatus("Please choose whether to allow optional session storage.");
    });

    const statusButton = document.getElementById("statusButton");
    const statusText = document.getElementById("statusText");
    if (statusButton && statusText) statusButton.addEventListener("click", function () {
        statusText.textContent = "Sample status: Your bike is marked as ready for its next routine check.";
    });

    const searchBox = document.getElementById("searchBox");
    const inventoryTable = document.getElementById("inventoryTable");
    if (searchBox && inventoryTable) searchBox.addEventListener("input", function () {
        const searchTerm = searchBox.value.toLowerCase().trim();
        inventoryTable.querySelectorAll("tr").forEach(row => {
            row.style.display = row.textContent.toLowerCase().includes(searchTerm) ? "" : "none";
        });
    });

    const bookingCounter = document.getElementById("bookingCounter");
    function refreshBookingCounter() {
        if (!bookingCounter) return;
        if (!hasOptionalConsent()) {
            bookingCounter.textContent = "Session counter disabled — allow optional storage to remember this information.";
            return;
        }
        try { bookingCounter.textContent = "Successful requests in this session: " + Number(sessionStorage.getItem(BOOKING_KEY) || "0"); }
        catch (error) { bookingCounter.textContent = "Session storage is unavailable in this browser."; }
    }
    refreshBookingCounter();

    const serviceForm = document.getElementById("serviceForm");
    const errorMessage = document.getElementById("errorMessage");
    const costText = document.getElementById("costText");
    const confirmation = document.getElementById("confirmation");
    if (serviceForm) serviceForm.addEventListener("submit", function (event) {
        event.preventDefault();
        const fullName = document.getElementById("fname").value.trim();
        const email = document.getElementById("email").value.trim();
        if (!fullName || !email) {
            if (errorMessage) errorMessage.textContent = "Please enter your name and email address.";
            return;
        }
        if (errorMessage) errorMessage.textContent = "";
        if (costText) costText.textContent = "Your request details are ready for review.";
        if (confirmation) confirmation.classList.add("show");
        if (hasOptionalConsent()) {
            try {
                const count = Number(sessionStorage.getItem(BOOKING_KEY) || "0") + 1;
                sessionStorage.setItem(BOOKING_KEY, String(count));
                refreshBookingCounter();
            } catch (error) {
                if (bookingCounter) bookingCounter.textContent = "Request prepared; browser session storage is unavailable.";
            }
        } else if (bookingCounter) {
            bookingCounter.textContent = "Request prepared. No session information was stored because permission was not granted.";
        }
        serviceForm.reset();
    });

    // Profile image preview before upload.
    const profileFile = document.getElementById("id_profile_image");
    const preview = document.getElementById("profileImagePreview");
    const initialPreview = document.getElementById("profileInitialPreview");
    const selectedName = document.getElementById("selectedProfileImageName");
    const photoStatus = document.getElementById("photoSelectionStatus");
    if (profileFile) profileFile.addEventListener("change", function () {
        const file = profileFile.files && profileFile.files[0];
        if (!file) return;
        if (selectedName) selectedName.textContent = file.name + " · " + (file.size / (1024 * 1024)).toFixed(2) + " MB";
        if (photoStatus) photoStatus.textContent = "Previewing the selected image. Save it to update your profile.";
        if (preview && file.type.startsWith("image/")) {
            const reader = new FileReader();
            reader.onload = function (event) {
                preview.src = event.target.result;
                preview.hidden = false;
                if (initialPreview) initialPreview.hidden = true;
            };
            reader.readAsDataURL(file);
        }
    });

    // Existing Lab 6 drag-and-drop upload affordance.
    const dropZone = document.getElementById("fileDropZone");
    const fileInput = document.getElementById("id_file");
    const fileName = document.getElementById("selectedFileName");
    if (dropZone && fileInput && fileName) {
        const defaultText = fileName.textContent;
        const displayFile = file => file ? fileName.textContent = file.name + " · " + (file.size / (1024 * 1024)).toFixed(2) + " MB" : fileName.textContent = defaultText;
        fileInput.addEventListener("change", () => displayFile(fileInput.files && fileInput.files[0]));
        ["dragenter", "dragover"].forEach(name => dropZone.addEventListener(name, event => { event.preventDefault(); dropZone.classList.add("is-dragover"); }));
        ["dragleave", "drop"].forEach(name => dropZone.addEventListener(name, event => { event.preventDefault(); dropZone.classList.remove("is-dragover"); }));
        dropZone.addEventListener("drop", event => {
            const files = event.dataTransfer && event.dataTransfer.files;
            if (files && files.length) { try { fileInput.files = files; displayFile(files[0]); } catch (error) { fileName.textContent = "Please use the browse files control to select your file."; } }
        });
    }
});
