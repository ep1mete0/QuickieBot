const changeBotStatus = async (status) => {
    if (!selected) return;

    fetch(`${API_URL}/api/users/chatbot/status`, {
        method: "POST",
        body: JSON.stringify({
            status: status,
            wa_id: selected
        })
    })
        .then(response => response.json())
        .then(data => {
            console.log(data);
        });
}