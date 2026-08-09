self.addEventListener(
    "push",
    function (event) {

        if (!event.data) {
            return;
        }


        const data =
            event.data.json();


        const title =
            data.title ||
            "MediBridge";


        const options = {

            body:
                data.body ||
                "You have a medication update.",

            icon:
                "/icon.png",

            badge:
                "/icon.png",

            requireInteraction:
                true,

            data: {
                url:
                    "http://127.0.0.1:5500"
            }
        };


        event.waitUntil(

            self.registration
                .showNotification(
                    title,
                    options
                )

        );

    }
);


self.addEventListener(
    "notificationclick",
    function (event) {

        event.notification.close();


        event.waitUntil(

            clients.openWindow(
                event.notification.data.url
            )

        );

    }
);