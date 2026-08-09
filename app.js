/* =========================================================
   MEDIBRIDGE
========================================================= */

const API_BASE = "http://127.0.0.1:8000";

/*
   Temporary test user.

   Later login system ke baad dynamically
   current logged-in user's ID use hoga.
*/
const CURRENT_USER_ID =
    "4bc8df9b-faef-4a90-8add-c01ff04532f5";


let selectedPrescriptionFile = null;

let extractedMedicines = [];

let scannedPrescriptionFilename = "";


/* =========================================================
   APP START
========================================================= */

document.addEventListener(
    "DOMContentLoaded",
    () => {

        updateGreeting();

        setupNavigation();

        setupPrescription();

        setupRefreshButtons();

        loadSchedules();

    }
);


/* =========================================================
   GREETING
========================================================= */

function updateGreeting() {

    const title =
        document.getElementById(
            "page-title"
        );

    if (!title) return;


    const hour =
        new Date().getHours();


    let greeting;


    if (hour >= 5 && hour < 12) {

        greeting = "Good morning";

    }

    else if (hour >= 12 && hour < 17) {

        greeting = "Good afternoon";

    }

    else if (hour >= 17 && hour < 21) {

        greeting = "Good evening";

    }

    else {

        greeting = "Good night";

    }


    title.textContent =
        `${greeting} 👋`;

}


/* =========================================================
   NAVIGATION
========================================================= */

function setupNavigation() {

    const buttons =
        document.querySelectorAll(
            ".nav-item[data-page]"
        );


    buttons.forEach(
        button => {

            button.addEventListener(
                "click",
                () => {

                    const page =
                        button.dataset.page;


                    buttons.forEach(
                        item =>
                            item.classList.remove(
                                "active"
                            )
                    );


                    button.classList.add(
                        "active"
                    );


                    document
                        .querySelectorAll(
                            ".page"
                        )
                        .forEach(
                            section =>
                                section.classList.remove(
                                    "active-page"
                                )
                        );


                    const target =
                        document.getElementById(
                            `page-${page}`
                        );


                    if (target) {

                        target.classList.add(
                            "active-page"
                        );

                    }


                    if (
                        page === "dashboard" ||
                        page === "schedule"
                    ) {

                        loadSchedules();

                    }

                }
            );

        }
    );

}


/* =========================================================
   REFRESH
========================================================= */

function setupRefreshButtons() {

    document
        .getElementById(
            "refresh-btn"
        )
        ?.addEventListener(
            "click",
            loadSchedules
        );


    document
        .getElementById(
            "schedule-refresh-btn"
        )
        ?.addEventListener(
            "click",
            loadSchedules
        );

}


/* =========================================================
   LOAD SCHEDULES
========================================================= */

async function loadSchedules() {

    try {

        const response =
            await fetch(
                `${API_BASE}/schedules/upcoming`
            );


        if (!response.ok) {

            throw new Error(
                "Could not load schedules."
            );

        }


        const data =
            await response.json();


        const schedules =
            data.schedules || [];


        updateStatistics(
            schedules
        );


        renderSchedules(
            "schedule-list",
            schedules
        );


        renderSchedules(
            "schedule-page-list",
            schedules
        );


    }

    catch (error) {

        console.error(
            "Schedule error:",
            error
        );


        updateStatistics([]);


        renderSchedules(
            "schedule-list",
            []
        );


        renderSchedules(
            "schedule-page-list",
            []
        );

    }

}


/* =========================================================
   STATISTICS
========================================================= */

function updateStatistics(
    schedules
) {

    const total =
        schedules.length;


    const taken =
        schedules.filter(
            item =>
                String(
                    item.status || ""
                ).toLowerCase() ===
                "taken"
        ).length;


    const missed =
        schedules.filter(
            item =>
                String(
                    item.status || ""
                ).toLowerCase() ===
                "missed"
        ).length;


    const upcoming =
        schedules.filter(
            item => {

                const status =
                    String(
                        item.status || ""
                    ).toLowerCase();


                return (
                    status === "pending" ||
                    status === "upcoming"
                );

            }
        ).length;


    setText(
        "total-doses",
        total
    );


    setText(
        "taken-doses",
        taken
    );


    setText(
        "missed-doses",
        missed
    );


    setText(
        "upcoming-doses",
        upcoming
    );

}


/* =========================================================
   RENDER SCHEDULE
========================================================= */

function renderSchedules(
    elementId,
    schedules
) {

    const container =
        document.getElementById(
            elementId
        );


    if (!container) return;


    if (!schedules.length) {

        container.innerHTML = `

            <div class="empty-state">

                <h3>
                    No upcoming medications
                </h3>

                <p>
                    You have no upcoming doses.
                </p>

            </div>

        `;

        return;

    }


    container.innerHTML =
        schedules.map(
            schedule => {

                const status =
                    String(
                        schedule.status ||
                        "pending"
                    ).toLowerCase();


                const taken =
                    status === "taken";


                const missed =
                    status === "missed";


                const name =
                    schedule.medication_name ||
                    schedule.medicine_name ||
                    schedule.name ||
                    "Medication";


                const strength =
                    schedule.strength ||
                    "";


                const instructions =
                    schedule.instructions ||
                    "";


                const time =
                    formatTime(
                        schedule.scheduled_time ||
                        schedule.time
                    );


                const id =
                    schedule.schedule_id ||
                    schedule.id ||
                    "";


                return `

                    <div class="schedule-card">

                        <div class="schedule-left">

                            <div class="med-icon">
                                💊
                            </div>


                            <div>

                                <h3>
                                    ${escapeHtml(name)}
                                </h3>


                                <div
                                    class="schedule-meta"
                                >

                                    ${escapeHtml(strength)}

                                    ${
                                        strength
                                            ? " • "
                                            : ""
                                    }

                                    ${escapeHtml(time)}

                                    ${
                                        instructions
                                            ? " • " +
                                              escapeHtml(
                                                  instructions
                                              )
                                            : ""
                                    }

                                </div>

                            </div>

                        </div>


                        <div>

                            <span
                                class="status ${escapeHtml(
                                    status
                                )}"
                            >
                                ${escapeHtml(
                                    status.toUpperCase()
                                )}
                            </span>


                            <button
                                class="take-btn"
                                data-schedule-id="${escapeHtml(
                                    id
                                )}"
                                ${
                                    taken ||
                                    missed
                                        ? "disabled"
                                        : ""
                                }
                            >

                                ${
                                    taken
                                        ? "✓ Taken"
                                        : missed
                                            ? "Missed"
                                            : "✓ Mark as Taken"
                                }

                            </button>

                        </div>

                    </div>

                `;

            }
        ).join("");


    container
        .querySelectorAll(
            ".take-btn:not(:disabled)"
        )
        .forEach(
            button => {

                button.addEventListener(
                    "click",
                    () =>
                        markMedicationTaken(
                            button.dataset.scheduleId
                        )
                );

            }
        );

}


/* =========================================================
   MARK TAKEN
========================================================= */

async function markMedicationTaken(
    scheduleId
) {

    if (!scheduleId) {

        showToast(
            "Schedule ID missing."
        );

        return;

    }


    try {

        const response =
            await fetch(
                `${API_BASE}/schedules/${encodeURIComponent(
                    scheduleId
                )}/taken`,
                {
                    method: "POST"
                }
            );


        const data =
            await response.json();


        if (!response.ok) {

            throw new Error(
                data.detail ||
                "Could not mark medication as taken."
            );

        }


        showToast(
            "Medication marked as taken ✓"
        );


        await loadSchedules();

    }

    catch (error) {

        console.error(error);

        showToast(
            error.message
        );

    }

}


/* =========================================================
   PRESCRIPTION SETUP
========================================================= */

function setupPrescription() {

    const fileInput =
        document.getElementById(
            "prescription-file"
        );


    const chooseButton =
        document.getElementById(
            "choose-prescription-btn"
        );


    const scanButton =
        document.getElementById(
            "scan-prescription-btn"
        );


    const selectedFile =
        document.getElementById(
            "selected-file"
        );


    const confirmButton =
        document.getElementById(
            "confirm-prescription-btn"
        );


    const checkbox =
        document.getElementById(
            "confirm-prescription"
        );


    const addMedicineButton =
        document.getElementById(
            "add-medicine-btn"
        );


    if (
        !fileInput ||
        !chooseButton ||
        !scanButton
    ) {

        console.error(
            "Prescription UI missing."
        );

        return;

    }


    /* CHOOSE */

    chooseButton.addEventListener(
        "click",
        () => {

            fileInput.click();

        }
    );


    /* FILE */

    fileInput.addEventListener(
        "change",
        () => {

            const file =
                fileInput.files?.[0];


            if (!file) return;


            const allowed = [
                "image/jpeg",
                "image/png",
                "image/webp"
            ];


            if (
                !allowed.includes(
                    file.type
                )
            ) {

                showToast(
                    "Only JPG, PNG and WEBP images are allowed."
                );


                fileInput.value = "";

                return;

            }


            selectedPrescriptionFile =
                file;


            selectedFile.textContent =
                `Selected: ${file.name}`;


            scanButton.disabled =
                false;

        }
    );


    /* SCAN */

    scanButton.addEventListener(
        "click",
        scanPrescription
    );


    /* ADD */

    addMedicineButton?.addEventListener(
        "click",
        addManualMedicine
    );


    /* CHECKBOX */

    checkbox?.addEventListener(
        "change",
        () => {

            if (
                checkbox.checked
            ) {

                confirmButton.classList.add(
                    "ready"
                );

            }

            else {

                confirmButton.classList.remove(
                    "ready"
                );

            }

        }
    );


    /* CONFIRM */

    confirmButton?.addEventListener(
        "click",
        confirmPrescription
    );

}


/* =========================================================
   SCAN PRESCRIPTION
========================================================= */

async function scanPrescription() {

    if (!selectedPrescriptionFile) {

        showToast(
            "Please choose a prescription first."
        );

        return;

    }


    const loading =
        document.getElementById(
            "ocr-loading"
        );


    const result =
        document.getElementById(
            "prescription-result"
        );


    const scanButton =
        document.getElementById(
            "scan-prescription-btn"
        );


    const formData =
        new FormData();


    formData.append(
        "file",
        selectedPrescriptionFile
    );


    loading.classList.remove(
        "hidden"
    );


    result.classList.add(
        "hidden"
    );


    scanButton.disabled =
        true;


    try {

        const response =
            await fetch(
                `${API_BASE}/prescriptions/scan`,
                {
                    method: "POST",
                    body: formData
                }
            );


        const data =
            await response.json();


        if (!response.ok) {

            throw new Error(
                data.detail ||
                "Prescription scan failed."
            );

        }


        /*
           IMPORTANT:
           Save OCR result globally.
        */

        extractedMedicines =
            data.medicines || [];


        scannedPrescriptionFilename =
            data.filename || "";


        /*
           Also expose them globally
           for debugging / compatibility.
        */

        window.detectedMedicines =
            extractedMedicines;


        window.scannedPrescriptionFilename =
            scannedPrescriptionFilename;


        renderPrescriptionResult(
            data
        );


        showToast(
            "Prescription scanned successfully ✓"
        );

    }

    catch (error) {

        console.error(
            "OCR error:",
            error
        );


        showToast(
            error.message
        );

    }

    finally {

        loading.classList.add(
            "hidden"
        );


        scanButton.disabled =
            false;

    }

}


/* =========================================================
   RENDER OCR RESULT
========================================================= */

function renderPrescriptionResult(
    data
) {

    const result =
        document.getElementById(
            "prescription-result"
        );


    const list =
        document.getElementById(
            "medicine-list"
        );


    const noMedicines =
        document.getElementById(
            "no-medicines"
        );


    const rawText =
        document.getElementById(
            "raw-ocr-text"
        );


    result.classList.remove(
        "hidden"
    );


    list.innerHTML = "";


    rawText.textContent =
        data.text || "";


    if (
        !extractedMedicines.length
    ) {

        noMedicines.classList.remove(
            "hidden"
        );

        return;

    }


    noMedicines.classList.add(
        "hidden"
    );


    extractedMedicines.forEach(
        medicine => {

            const item =
                document.createElement(
                    "div"
                );


            item.className =
                "medicine-item";


            const name =
                medicine.medicine_name ||
                medicine.name ||
                "Unknown medicine";


            const strength =
                medicine.strength ||
                "Not detected";


            const dosage =
                medicine.dosage ||
                "Not detected";


            const frequency =
                medicine.frequency ||
                "Not detected";


            const instructions =
                medicine.instructions ||
                "Not detected";


            let confidence =
                Number(
                    medicine.confidence ?? 0
                );


            if (
                confidence <= 1
            ) {

                confidence *= 100;

            }


            confidence =
                Math.round(
                    confidence
                );


            item.innerHTML = `

                <div class="medicine-info">

                    <h4>
                        ${escapeHtml(name)}
                    </h4>

                    <p>
                        Strength:
                        ${escapeHtml(strength)}
                    </p>

                    <p>
                        Dosage:
                        ${escapeHtml(dosage)}
                    </p>

                    <p>
                        Frequency:
                        ${escapeHtml(frequency)}
                    </p>

                    <p>
                        Instructions:
                        ${escapeHtml(
                            instructions
                        )}
                    </p>

                </div>


                <div
                    class="confidence ${
                        confidence >= 80
                            ? "good"
                            : "warning"
                    }"
                >

                    OCR confidence:
                    ${confidence}%

                </div>

            `;


            list.appendChild(
                item
            );

        }
    );

}


/* =========================================================
   ADD MANUAL MEDICINE
========================================================= */

function addManualMedicine() {

    const name =
        document.getElementById(
            "medicine-name"
        ).value.trim();


    const strength =
        document.getElementById(
            "medicine-strength"
        ).value.trim();


    const dosage =
        document.getElementById(
            "medicine-dosage"
        ).value.trim();


    const frequency =
        document.getElementById(
            "medicine-frequency"
        ).value;


    const instructions =
        document.getElementById(
            "medicine-instructions"
        ).value.trim();


    if (!name) {

        showToast(
            "Enter medicine name."
        );

        return;

    }


    const medicine = {

        medicine_name: name,

        strength: strength,

        dosage: dosage,

        frequency: frequency,

        instructions: instructions,

        confidence: 1,

        needs_review: false

    };


    extractedMedicines.push(
        medicine
    );


    window.detectedMedicines =
        extractedMedicines;


    renderPrescriptionResult({

        medicines:
            extractedMedicines,

        text:
            document.getElementById(
                "raw-ocr-text"
            ).textContent

    });


    document.getElementById(
        "medicine-name"
    ).value = "";


    document.getElementById(
        "medicine-strength"
    ).value = "";


    document.getElementById(
        "medicine-dosage"
    ).value = "";


    document.getElementById(
        "medicine-frequency"
    ).value = "";


    document.getElementById(
        "medicine-instructions"
    ).value = "";


    showToast(
        "Medicine added ✓"
    );

}


/* =========================================================
   CONFIRM PRESCRIPTION
========================================================= */

async function confirmPrescription() {

    const checkbox =
        document.getElementById(
            "confirm-prescription"
        );


    if (
        checkbox &&
        !checkbox.checked
    ) {

        showToast(
            "Please confirm the medicine details first."
        );

        return;

    }


    if (
        !extractedMedicines.length
    ) {

        showToast(
            "No medicines detected."
        );

        return;

    }


    const button =
        document.getElementById(
            "confirm-prescription-btn"
        );


    button.disabled =
        true;


    button.textContent =
        "Saving...";


    try {

        const payload = {

            user_id:
                CURRENT_USER_ID,

            filename:
                scannedPrescriptionFilename,

            medicines:
                extractedMedicines.map(
                    medicine => ({

                        medicine_name:
                            medicine.medicine_name ||
                            medicine.name ||
                            "",

                        strength:
                            medicine.strength ||
                            null,

                        dosage:
                            medicine.dosage ||
                            null,

                        frequency:
                            medicine.frequency ||
                            null,

                        instructions:
                            medicine.instructions ||
                            null,

                        confidence:
                            medicine.confidence != null
                                ? Number(
                                    medicine.confidence
                                  )
                                : null

                    })
                )

        };


        console.log(
            "Confirm payload:",
            payload
        );


        const response =
            await fetch(
                `${API_BASE}/prescriptions/confirm`,
                {

                    method: "POST",

                    headers: {
                        "Content-Type":
                            "application/json"
                    },

                    body:
                        JSON.stringify(
                            payload
                        )

                }
            );


        const data =
            await response.json();


        console.log(
            "Confirmation response:",
            data
        );


        if (!response.ok) {

            throw new Error(
                data.detail ||
                "Could not confirm prescription."
            );

        }


        /*
           SUCCESS
        */

        button.textContent =
            "✓ Prescription Confirmed";


        button.style.background =
            "#16a34a";


        showToast(
            "Prescription confirmed successfully ✓"
        );


        /*
           Refresh dashboard/schedule
        */

        await loadSchedules();


        /*
           Move user to schedule
        */

        setTimeout(
            () => {

                const scheduleButton =
                    document.querySelector(
                        '.nav-item[data-page="schedule"]'
                    );


                scheduleButton?.click();

            },
            700
        );


    }

    catch (error) {

        console.error(
            "Confirmation error:",
            error
        );


        showToast(
            error.message
        );


        button.disabled =
            false;


        button.textContent =
            "✓ Confirm Prescription";

    }

}


/* =========================================================
   TIME
========================================================= */

function formatTime(
    value
) {

    if (!value) {

        return "Time not set";

    }


    const date =
        new Date(value);


    if (
        Number.isNaN(
            date.getTime()
        )
    ) {

        return String(value);

    }


    return date.toLocaleTimeString(
        [],
        {
            hour: "2-digit",
            minute: "2-digit"
        }
    );

}


/* =========================================================
   TEXT
========================================================= */

function setText(
    id,
    value
) {

    const element =
        document.getElementById(
            id
        );


    if (element) {

        element.textContent =
            value;

    }

}


/* =========================================================
   TOAST
========================================================= */

function showToast(
    message
) {

    const toast =
        document.getElementById(
            "toast"
        );


    if (!toast) {

        return;

    }


    toast.textContent =
        message;


    toast.classList.remove(
        "hidden"
    );


    clearTimeout(
        window.toastTimer
    );


    window.toastTimer =
        setTimeout(
            () => {

                toast.classList.add(
                    "hidden"
                );

            },
            3000
        );

}


/* =========================================================
   HTML ESCAPE
========================================================= */

function escapeHtml(
    value
) {

    const div =
        document.createElement(
            "div"
        );


    div.textContent =
        value ?? "";


    return div.innerHTML;

}

// ============================================================
// MEDIBRIDGE WEB PUSH NOTIFICATIONS - FINAL
// ============================================================

const API_URL = "http://127.0.0.1:8000";


// ============================================================
// GET VAPID PUBLIC KEY
// ============================================================

async function getVapidPublicKey() {

    const response = await fetch(
        `${API_URL}/notifications/vapid-public-key`,
        {
            method: "GET",
            cache: "no-store"
        }
    );

    if (!response.ok) {
        throw new Error(
            `Unable to fetch VAPID public key: ${response.status}`
        );
    }

    const data = await response.json();

    console.log("VAPID endpoint response:", data);

    let key = "";

    if (typeof data === "string") {
        key = data;
    }
    else if (data && typeof data === "object") {
        key =
            data.public_key ||
            data.vapid_public_key ||
            data.key ||
            data.publicKey ||
            data.vapidPublicKey ||
            "";
    }

    if (
        !key ||
        typeof key !== "string" ||
        key.trim().length < 20
    ) {
        throw new Error(
            "Backend did not return a valid VAPID public key."
        );
    }

    return key.trim();
}


// ============================================================
// VAPID KEY → UINT8 ARRAY
// ============================================================

function urlBase64ToUint8Array(base64String) {

    const padding =
        "=".repeat(
            (4 - base64String.length % 4) % 4
        );

    const base64 =
        (base64String + padding)
            .replace(/-/g, "+")
            .replace(/_/g, "/");

    const rawData =
        window.atob(base64);

    const outputArray =
        new Uint8Array(rawData.length);

    for (
        let i = 0;
        i < rawData.length;
        i++
    ) {
        outputArray[i] =
            rawData.charCodeAt(i);
    }

    return outputArray;
}


// ============================================================
// ENABLE NOTIFICATIONS
// ============================================================

async function enableNotifications() {

    try {

        // ------------------------------------------------------
        // Browser support
        // ------------------------------------------------------

        if (!("Notification" in window)) {

            console.error(
                "Notifications are not supported."
            );

            return false;
        }


        if (!("serviceWorker" in navigator)) {

            console.error(
                "Service Worker is not supported."
            );

            return false;
        }


        // ------------------------------------------------------
        // Notification permission
        // ------------------------------------------------------

        let permission =
            Notification.permission;

        if (permission === "default") {

            permission =
                await Notification.requestPermission();
        }


        if (permission !== "granted") {

            console.warn(
                "Notification permission:",
                permission
            );

            return false;
        }


        console.log(
            "✅ Notification permission granted."
        );


        // ------------------------------------------------------
        // Service Worker
        // ------------------------------------------------------

        const registration =
            await navigator.serviceWorker.register(
                "./service-worker.js"
            );


        console.log(
            "✅ Service Worker registered."
        );


        await navigator.serviceWorker.ready;


        console.log(
            "✅ Service Worker ready."
        );


        // ------------------------------------------------------
        // VAPID public key
        // ------------------------------------------------------

        const vapidPublicKey =
            await getVapidPublicKey();


        console.log(
            "✅ VAPID public key loaded."
        );


        // ------------------------------------------------------
        // Existing subscription
        // ------------------------------------------------------

        let subscription =
            await registration.pushManager
                .getSubscription();


        // ------------------------------------------------------
        // Create subscription
        // ------------------------------------------------------

        if (!subscription) {

            subscription =
                await registration.pushManager.subscribe({

                    userVisibleOnly: true,

                    applicationServerKey:
                        urlBase64ToUint8Array(
                            vapidPublicKey
                        )
                });


            console.log(
                "✅ Push subscription created."
            );

        }
        else {

            console.log(
                "✅ Existing push subscription found."
            );
        }


        // ------------------------------------------------------
        // USER ID
        // ------------------------------------------------------
        //
        // Tumhare existing app.js me CURRENT_USER_ID already hai.
        //
        // localStorage me nahi hua to wahi ID use hogi.
        // ------------------------------------------------------

        const userId =
            localStorage.getItem("user_id") ||
            CURRENT_USER_ID;


        if (!userId) {

            console.error(
                "❌ user_id not available."
            );

            return false;
        }


        // Save it for future use

        localStorage.setItem(
            "user_id",
            userId
        );


        console.log(
            "Using user_id:",
            userId
        );


        // ------------------------------------------------------
        // Send subscription to backend
        // ------------------------------------------------------

        const subscriptionJson =
            subscription.toJSON();


        const saveResponse =
            await fetch(
                `${API_URL}/notifications/register-device`,
                {
                    method: "POST",

                    headers: {
                        "Content-Type":
                            "application/json"
                    },

                    body: JSON.stringify({

                        user_id:
                            userId,

                        token:
                            subscriptionJson.endpoint,

                        platform:
                            "web",

                        subscription:
                            subscriptionJson
                    })
                }
            );


        if (!saveResponse.ok) {

            const errorText =
                await saveResponse.text();

            console.error(
                "❌ Device registration failed:",
                errorText
            );

            throw new Error(
                "Device notification registration failed."
            );
        }


        console.log(
            "✅ Device notification subscription registered."
        );


        showToast(
            "🔔 Notifications enabled successfully"
        );


        return true;

    }

    catch (error) {

        console.error(
            "❌ Notification setup failed:",
            error
        );


        showToast(
            "Notification setup failed: " +
            error.message
        );


        return false;
    }
}


// ============================================================
// START NOTIFICATION SYSTEM
// ============================================================

document.addEventListener(
    "DOMContentLoaded",
    async function () {

        console.log(
            "MediBridge notification system starting..."
        );


        try {

            // --------------------------------------------------
            // Save temporary/current user ID
            // --------------------------------------------------

            if (
                typeof CURRENT_USER_ID !== "undefined" &&
                !localStorage.getItem("user_id")
            ) {

                localStorage.setItem(
                    "user_id",
                    CURRENT_USER_ID
                );
            }


            // --------------------------------------------------
            // Enable notifications
            // --------------------------------------------------

            await enableNotifications();

        }

        catch (error) {

            console.error(
                "❌ Notification initialization failed:",
                error
            );
        }

    }
);