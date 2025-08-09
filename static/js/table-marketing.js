document.addEventListener('DOMContentLoaded', () => {
    
    // Modal
    const modal = document.createElement('div');
    modal.innerHTML= `
    <div class="modal modal-xl fade" id="staticBackdrop3" data-bs-backdrop="static" data-bs-keyboard="false" tabindex="-1"
        aria-labelledby="staticBackdrop3Label" aria-hidden="true">
        <div class="modal-dialog modal-dialog-scrollable">
            <div class="modal-content">
                <div class="modal-header">
                    <h5 class="modal-title" id="staticBackdrop3Label">Campañas</h5>
                    <button type="button" class="btn-close" data-bs-dismiss="modal" aria-label="Close"></button>
                </div>
    <div class="modal-body">
        <div class="mb-3 d-flex gap-2 align-items-end">
            <div>
                <label for="filter-campaign-name" class="form-label mb-0">Filtrar por nombre:</label>
                <input type="text" id="filter-campaign-name" class="form-control" placeholder="Nombre de campaña">
            </div>
            <div>
                <label for="filter-campaign-date" class="form-label mb-0">Filtrar por fecha:</label>
                <input type="date" id="filter-campaign-date" class="form-control">
            </div>
            <button id="filter-campaign-btn" class="btn btn-outline-primary">Filtrar</button>
            <button id="clear-filter-campaign-btn" class="btn btn-outline-secondary">Limpiar</button>
        </div>
        <div class="table-responsive">
            <table class="table">
                <thead>
                    <tr>
                    <th scope="col">Nombre de Campaña</th>
                    <th scope="col">Fecha de lanzamiento</th>
                    <th scope="col">Usuarios</th>
                    </tr>
                </thead>
                <tbody id="campaign-list">
                </tbody>
            </table>
            <div>
            </div>
                <div class="modal-footer">
                    <button type="button" class="btn btn-secondary" data-bs-dismiss="modal">Cerrar</button>
                </div>
            </div>
        </div>
    </div>
    `

    document.body.append(modal)
    
    // tableButton      
    const tableButton = document.createElement("button");
    tableButton.classList.add("btn", "btn-primary", "position-fixed", "end-0", "m-3")
    tableButton.style.bottom = "40%"
    tableButton.innerHTML = `<i class="fa fa-paper-plane"></i>
`;
    tableButton.addEventListener("click", () => {
        const staticBackdrop = new bootstrap.Modal(document.getElementById('staticBackdrop3'))

        staticBackdrop.show()
    });
    document.body.append(tableButton);

    // fech campaigns
    const campaings = []
    const campaingsList = document.getElementById("campaign-list");

    campaingsList.innerHTML = `<div class="spinner-border" id="spinner-table-marketing" role="status">
                                 <span class="visually-hidden">Loading...</span>
                                </div>`

    let allCampaigns = [];
    function renderCampaigns(filteredCampaigns) {
        campaingsList.innerHTML = '';
        for (const campaign of filteredCampaigns) {
            const row = document.createElement("tr");
            // Mostrar solo los primeros 3 números telefónicos, sin corchetes ni comillas
            let phonesArr = Array.isArray(campaign.phones) ? campaign.phones : String(campaign.phones).replace(/\[|\]|"|'/g, '').split(',').map(p => p.trim()).filter(Boolean);
            let phonesToShow = phonesArr.slice(0, 1);
            let phonesHtml = phonesToShow.map(phone => `<div>${phone}</div>`).join('');
            row.innerHTML = `
                <th scope="row">${campaign.name}</th>
                <td>${campaign.created_at}</td>
                <td>${phonesHtml}</td>
            `;

            // Crear menú oculto para los teléfonos restantes
            if (phonesArr.length > 0) {
                const menu = document.createElement('div');
                menu.style.position = 'absolute';
                menu.style.background = '#fff';
                menu.style.border = '1px solid #ccc';
                menu.style.padding = '10px';
                menu.style.boxShadow = '0 2px 8px rgba(0,0,0,0.15)';
                menu.style.display = 'none';
                menu.style.zIndex = 9999;
                menu.className = 'phones-dropdown-menu';
                menu.innerHTML = `<strong>Más teléfonos:</strong><br>` + phonesArr.slice(0).map(phone => `<div>*${phone}</div>`).join('');
                document.body.appendChild(menu);

                row.addEventListener('click', function(e) {
                    document.querySelectorAll('.phones-dropdown-menu').forEach(m => m.style.display = 'none');
                    const rect = row.getBoundingClientRect();
                    menu.style.left = (rect.right + window.scrollX - 200) + 'px';
                    menu.style.top = (rect.top + window.scrollY) + 'px';
                    menu.style.display = 'block';
                    e.stopPropagation();
                });

                document.addEventListener('click', function hideMenu(e) {
                    if (!menu.contains(e.target)) {
                        menu.style.display = 'none';
                    }
                });
            }

            campaingsList.appendChild(row);
        }
    }

    fetch(`${API_URL}/api/chatbot/campaigns`)
        .then(response => response.json())
        .then(data => {
            document.getElementById("spinner-table-marketing").remove();
            allCampaigns = data;
            renderCampaigns(allCampaigns);
        })
        .catch(error => console.error('Error fetching campaigns:', error));

    // Filtros
    document.addEventListener('input', function(e) {
        if (e.target && (e.target.id === 'filter-campaign-name' || e.target.id === 'filter-campaign-date')) {
            applyFilters();
        }
    });
    document.addEventListener('click', function(e) {
        if (e.target && e.target.id === 'filter-campaign-btn') {
            applyFilters();
        }
        if (e.target && e.target.id === 'clear-filter-campaign-btn') {
            document.getElementById('filter-campaign-name').value = '';
            document.getElementById('filter-campaign-date').value = '';
            renderCampaigns(allCampaigns);
        }
    });

    function applyFilters() {
        const nameValue = document.getElementById('filter-campaign-name').value.toLowerCase();
        const dateValue = document.getElementById('filter-campaign-date').value;
        let filtered = allCampaigns.filter(campaign => {
            let matchName = !nameValue || campaign.name.toLowerCase().includes(nameValue);
            let matchDate = !dateValue || (campaign.created_at && campaign.created_at.startsWith(dateValue));
            return matchName && matchDate;
        });
        renderCampaigns(filtered);
    }
})
