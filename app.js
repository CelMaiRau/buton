async function fetchDevices() {
    const res = await fetch("/api/devices");
    return await res.json();
}

function formatDate(dt) {
    if (!dt) return "";
    const d = new Date(dt);
    return d.toLocaleString();
}

async function renderDevices() {
    const filter = document.getElementById("filter")?.value || "all";
    const search = document.getElementById("search")?.value.toLowerCase() || "";
    const table = document.querySelector("#deviceTable tbody");

    const devices = await fetchDevices();
    const existingRows = {};

    // colectăm rândurile existente după ID
    for (let row of table.rows) {
        const id = row.cells[0].innerText;
        existingRows[id] = row;
    }

    // procesăm fiecare device
    for (let id in devices) {
        const d = devices[id];

        // filtrare
        const statusText = d.online ? "online" : "offline";
        let show = true;
        if (filter === "online" && !d.online) show = false;
        if (filter === "offline" && d.online) show = false;
        if (filter === "alarms" && d.button === 0) show = false;
        if (search && !id.toLowerCase().includes(search)) show = false;

        if (!show) {
            if (existingRows[id]) existingRows[id].style.display = "none";
            continue;
        }

        if (existingRows[id]) {
            // actualizăm rând existent
            const row = existingRows[id];
            row.style.display = "";
            row.cells[1].innerText = d.button;
            row.cells[2].innerText = d.battery + "%";
            row.cells[3].innerText = formatDate(d.last_event);
            row.cells[4].innerHTML = `<span class="status-dot ${d.online ? 'online' : 'offline'}"></span>${statusText.charAt(0).toUpperCase() + statusText.slice(1)}`;
            row.cells[5].innerText = d.location;
        } else {
            // creăm rând nou
            const tr = document.createElement("tr");
            tr.innerHTML = `
                <td>${id}</td>
                <td>${d.button}</td>
                <td>${d.battery}%</td>
                <td>${formatDate(d.last_event)}</td>
                <td><span class="status-dot ${d.online ? 'online' : 'offline'}"></span>${statusText.charAt(0).toUpperCase() + statusText.slice(1)}</td>
                <td>${d.location}</td>
                <td>
                    <button class="resolve" onclick="resolveAlarm('${id}')">Rezolvă</button>
                    <button class="delete" onclick="deleteDevice('${id}')">Șterge</button>
                </td>
            `;
            table.appendChild(tr);
        }
    }
}

async function addDevice() {
    const id = document.getElementById("newId").value;
    const loc = document.getElementById("newLoc").value;
    if (!id || !loc) return alert("Completează toate câmpurile!");
    const res = await fetch("/api/add", {
        method: "POST",
        headers: {"Content-Type":"application/json"},
        body: JSON.stringify({id, location: loc})
    });
    if (res.ok) {
        document.getElementById("newId").value = "";
        document.getElementById("newLoc").value = "";
        renderDevices();
    } else {
        const err = await res.json();
        alert(err.detail);
    }
}

async function resolveAlarm(id) {
    await fetch(`/api/resolve/${id}`, {method:"POST"});
    renderDevices();
}

async function deleteDevice(id) {
    if (!confirm("Sigur vrei să ștergi device-ul?")) return;
    await fetch(`/api/delete/${id}`, {method:"DELETE"});
    renderDevices();
}

document.getElementById("filter")?.addEventListener("change", renderDevices);
document.getElementById("search")?.addEventListener("input", renderDevices);

setInterval(renderDevices, 5000);
renderDevices();
