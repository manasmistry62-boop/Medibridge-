// ============================================================
// MediBridge Service Worker
// ============================================================

self.addEventListener("install", (event) => {

    console.log(
        "MediBridge Service Worker installed."
    );

    self.skipWaiting();
});


self.addEventListener("activate", (event) => {

    console.log(
        "MediBridge Service Worker activated."
    );

    event.waitUntil(
        self.clients.claim()
    );
});


// ============================================================
// PUSH NOTIFICATION
// ============================================================

self.addEventListener("push", (event) => {

    let data = {};

    try {

        data = event.data
            ? event.data.json()
            : {};

    } catch (error) {

        console.error(
            "Push data parsing failed:",
            error
        );

        data = {
            title: "MediBridge",
            message: "You have a medication reminder."
        };
    }


    const title =
        data.title ||
        "💊 MediBridge Reminder";


    const options = {

        body:
            data.message ||
            data.body ||
            "It's time to take your medicine.",

        icon:
            "/icon-192.png",

        badge:
            "/icon-192.png",

        data:
            data.data || {},

        requireInteraction:
            true
    };


    event.waitUntil(

        self.registration.showNotification(
            title,
            options
        )

    );
});


// ============================================================
// NOTIFICATION CLICK
// ============================================================

self.addEventListener(
    "notificationclick",
    (event) => {

        event.notification.close();


        event.waitUntil(

            clients.matchAll({
                type: "window",
                includeUncontrolled: true
            })

            .then((clientList) => {

                for (const client of clientList) {

                    if (
                        "focus" in client
                    ) {

                        return client.focus();
                    }
                }


                if (
                    clients.openWindow
                ) {

                    return clients.openWindow(
                        "http://127.0.0.1:5500/"
                    );
                }

            })

        );
    }
);