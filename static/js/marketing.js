document.addEventListener("DOMContentLoaded", async () => {
    // Modal
    const clients = []

    const modal = document.createElement("div")

    const response = await window.fetch("/api/chatbot/campaign-users")

    if (!response.ok) {
        throw new Error(`Response status: ${response.status}`);
    }


    const json = await response.json();

    for (let index = 0; index < json.length; index++) {
        const element = json[index];
        if (element.phone) {
            clients.push(element)
        }
    }

    modal.innerHTML = `
    <div class="modal modal-xl fade" id="staticBackdrop2" data-bs-backdrop="static" data-bs-keyboard="false" tabindex="-1"
        aria-labelledby="staticBackdrop2Label" aria-hidden="true">
        <div class="modal-dialog modal-dialog-scrollable">
            <div class="modal-content">
                <div class="modal-header">
                    <h5 class="modal-title" id="staticBackdrop2Label">Nueva campaña</h5>
                    <button type="button" class="btn-close" data-bs-dismiss="modal" aria-label="Close"></button>
                </div>
                <div class="modal-body">

                    <div class="container">
                        <div class="row">
                            <div class="col">
                                <div class="form-group mb-2">
                                    <input id="campaign-name" placeholder="Nombre de la campaña*" type="text"
                                        class="form-control" required />
                                </div>

                                <div class="form-group mb-2">
                                    <select class="form-select" id="campaign_type" aria-label="Promoción">
                                        <option value="promotion" selected>Promoción</option>
                                        <option value="survey">Encuesta</option>
                                    </select>
                                </div>

                                <div class="form-group mb-2">
                                    <textarea class="form-control" id="campaign-message"
                                        placeholder="Escribe tu mensaje aquí... Usa *negritas*, _cursivas_, ~tachado~, y Enter para saltos de línea.*"
                                        rows="5" required></textarea>
                                </div>
                                <div class="form-group mb-2">
                                    <label for="campaign-name" class="form-label">
                                    <b>Imagen</b>
                                  </label>
                                    <input id="campaign-image-url" placeholder="URL de la imagen*" type="file"
                                        class="form-control" required />
                                </div>


                                <label for="campaign-name" class="form-label">
                                    <b>URL</b>
                                  </label>
                                <div class="input-group">
                                    <input type="text" placeholder="Url del boton*" class="form-control" id="campaign-button-url">
                                </div>

                                <hr />

                            </div>
                            <div class="col">
                                <div id="campaign_preview">
                                    <div class="card" style="max-width: 300px">
                                        <img src="/static/images/placeholder.png" id="cover" class="card-img-top"
                                            alt="URL invalida">
                                        <div class="card-body">
                                            <p class="card-text" id="output-message"></p>
                                        </div>
                                        <ul class="list-group list-group-flush">
                                            <li class="list-group-item">
                                                <center>
                                                    <i class="fa fa-link"></i>
                                                    
                                                    Visitar tienda
                                                </center>
                                            </li>
                                        </ul>
                                    </div>
                                </div>
                            </div>
                        </div>
                    </div>


                    <h5>Clientes <span id="clients-length"></span></h5>
                    <div class="form-group mb-2">
                        <input id="campaign-search" placeholder="Buscar por Nombre, Whatsapp" type="text"
                            class="form-control" />
                    </div>

                    <hr />
                    <table class="table">
                        <thead>
                            <tr>
                                <th scope="col">
                                    <input id="main-checkbox-app" type="checkbox" checked />
                                </th>
                                <th scope="col">Nombre</th>
                                <th scope="col">Número de Whatsapp</th>
                            </tr>
                        </thead>
                        <tbody id="client-list"></tbody>
                    </table>
                </div>

                <div class="modal-footer">
                    <button type="button" class="btn btn-secondary" data-bs-dismiss="modal">Cerrar</button>
                    <button type="button" class="btn btn-primary" id="button_save_campaign">Enviar campaña</button>
                </div>
            </div>
        </div>
    </div>
    `
    document.body.append(modal)

    // Button
    const campaignButton = document.createElement("button");
    campaignButton.classList.add("btn", "btn-primary", "position-fixed", "end-0", "m-3")
    campaignButton.style.bottom = "60%"
    campaignButton.innerHTML = `<i class="fa fa-message"></i>`;

    campaignButton.addEventListener("click", async () => {
        const staticBackdrop = new bootstrap.Modal(document.getElementById('staticBackdrop2'))

        staticBackdrop.show()
    })


    document.body.append(campaignButton)



    // Form
    const cover = document.getElementById("cover")
    const name = document.getElementById("campaign-name")
    const message = document.getElementById("campaign-message")
    const image = document.getElementById("campaign-image-url")
    const campaignButtonUrl = document.getElementById("campaign-button-url")
    const output = document.getElementById("output-message")

    message.addEventListener("input", (e) => {
        const formatted = e.target.value
            .replace(/(\*){1}([^*]+)\1/g, '<strong>$2</strong>')     // *negrita*
            .replace(/(_){1}([^_]+)\1/g, '<em>$2</em>')              // _cursiva_
            .replace(/(~){1}([^~]+)\1/g, '<s>$2</s>')                // ~tachado~
            .replace(/```([^`]+)```/g, '<code>$1</code>')            // ```monoespaciado```
            .replace(/\n/g, '<br>');                                 // saltos de línea

        output.innerHTML = formatted
    })

    image.addEventListener("change", (e) => {
        const archivo = e.target.files[0];

        if (archivo) {
            const lector = new FileReader();

            lector.onload = function () {
                const base64 = lector.result;
                fetch("api/chatbot/upload-base64-image/", {
                    method: "POST",
                    headers: {
                        "Content-Type": "application/json"
                    },
                    body: JSON.stringify({ image_base64: base64 })
                })
                    .then(res => res.json())
                    .then(data => {
                        cover.src = data.url;
                        console.log("📸 Imagen en base64:", data.url);
                        console.log("Imagen subida a:", data.url);
                    })
                    .catch(console.error);
            };

            lector.onerror = function (error) {
                console.error("❌ Error al leer el archivo:", error);
            };

            lector.readAsDataURL(archivo); // Aquí ocurre la magia 🪄
        }
    });

    // Clients
    const clientList = document.getElementById("client-list")

    clients.forEach((e) => {
        const tr = document.createElement("tr")
        tr.innerHTML = `
            <tr>
                <th scope="row">
                    <input class="customer-check" id="${e.phone}" type="checkbox" checked />
                </th>
                <td>${e.name}</td>
                <td>${e.phone}</td>
            </tr>        
        `
        clientList.appendChild(tr)
    })


    // Handle Checkbox
    const checkboxApp = document.getElementById("main-checkbox-app")

    checkboxApp.addEventListener("change", (e) => {
        const els = document.getElementsByClassName("customer-check")

        for (let index = 0; index < els.length; index++) {
            let element = els[index];
            element.checked = e.target.checked ? true : false
        }
    })

    // Campaign Type
    const campaign_type = document.getElementById("campaign_type")

    campaign_type.addEventListener("change", (e) => {
        if (e.target.value == "survey") {
            cover.style.display = "none"
            message.value = "¿Nos ayudas respondiendo una encuesta rápida? (Solo toma 1 minutico 😉)"
            message.disabled = true
            output.textContent = "¿Nos ayudas respondiendo una encuesta rápida? (Solo toma 1 minutico 😉)"
            image.style.display = "none"
        } else {
            cover.style.display = "block"
            message.value = ""
            message.disabled = false
            output.textContent = ""
            image.style.display = "block"
        }
    })


    // Handle Search
    const campaignSearch = document.getElementById("campaign-search")

    campaignSearch.addEventListener("input", (e) => {
        const query = e.target.value.toLowerCase()

        if(query.length === 0){
            for (let index = 0; index < clientList.rows.length; index++) {
                const element = clientList.rows[index];
                element.style.display = "table-row"
            }
            return
        }

        for (let index = 0; index < clientList.rows.length; index++) {
            const element = clientList.rows[index];
            if(simpleMatch(element.innerText, query)){
                element.style.display = "table-row";
            }else{
                element.style.display = "none";
            }
        }
    })



    // Handle Submit
    const button_save_campaign = document.getElementById("button_save_campaign")

    button_save_campaign.onclick = async () => {
        const customers = document.getElementsByClassName("customer-check")
        phones = []

        if (name.value.length === 0) {
            name.focus()
            return
        }

        if (message.value.length === 0) {
            message.focus()
            return
        }

        if (image.value.length === 0 && campaign_type.value == "promotion") {
            image.focus()
            return
        }

        if (campaignButtonUrl.value.length === 0 && campaign_type.value == "promotion") {
            campaignButtonUrl.focus()
            return
        }


        for (let index = 0; index < customers.length; index++) {
            const element = customers[index];
            if (element.checked) {
                phones.push(element.id)
            }
        }

        const url = new URL(campaignButtonUrl.value);

        const response = await window.fetch("/api/chatbot/campaign", {
            "method": "POST",
            "body": JSON.stringify({
                name: name.value,
                message: message.value.trim().replace(/\n/g, '\n'),
                phones: phones,
                campaign_type: campaign_type.value,
                image: cover.src,
                button: url.pathname + url.search
            })
        })

        if (!response.ok) {
            throw new Error(`Response status: ${response.status}`);
        }

        const json = await response.json();


        // Initial Values
        name.value = ""
        name.focus()

        message.value = ""

        campaign_type.value = "promotion"

        image.style.display = "block"
        image.value = ""
        cover.style.display = "block"
        cover.src = "/static/images/placeholder.png"
        message.disabled = false
        campaignButtonUrl.value = ""
        output.textContent = ""

        checkboxApp.checked = true

        for (let index = 0; index < customers.length; index++) {
            let element = customers[index];
            element.checked = true
        }

        window.alert(json)
    }

})