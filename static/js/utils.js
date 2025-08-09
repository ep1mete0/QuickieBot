const formatearFechaMensaje = (fechaISO) => {
    const date = new Date(fechaISO);
    const ahora = new Date();

    const msEnUnMinuto = 60 * 1000;
    const msEnUnaHora = 60 * msEnUnMinuto;
    const msEnUnDia = 24 * msEnUnaHora;

    const diferencia = ahora - date;

    // Hoy
    if (date.toDateString() === ahora.toDateString()) {
        if (diferencia < msEnUnMinuto) return "Hace unos segundos";
        if (diferencia < msEnUnaHora) return `Hace ${Math.floor(diferencia / msEnUnMinuto)} min`;

        return date.toLocaleTimeString("es-CO", {
            hour: "numeric",
            minute: "2-digit",
            hour12: true
        });
    }

    // Ayer
    const ayer = new Date();
    ayer.setDate(ahora.getDate() - 1);
    if (date.toDateString() === ayer.toDateString()) {
        return "Ayer";
    }

    // Esta semana (mismo año y semana)
    const getSemana = fecha => {
        const primerDiaDelAño = new Date(fecha.getFullYear(), 0, 1);
        const dias = Math.floor((fecha - primerDiaDelAño) / msEnUnDia);
        return Math.ceil((dias + primerDiaDelAño.getDay() + 1) / 7);
    };

    if (
        date.getFullYear() === ahora.getFullYear() &&
        getSemana(date) === getSemana(ahora)
    ) {
        return date.toLocaleDateString("es-CO", { weekday: "long" }); // ej: "martes"
    }

    // Semana pasada
    if (
        date.getFullYear() === ahora.getFullYear() &&
        getSemana(date) === getSemana(ahora) - 1
    ) {
        return "Semana pasada";
    }

    // Este año
    if (date.getFullYear() === ahora.getFullYear()) {
        return date.toLocaleDateString("es-CO", {
            day: "numeric",
            month: "long"
        }); // ej: "16 de junio"
    }

    // Otro año
    return date.toLocaleDateString("es-CO", {
        day: "numeric",
        month: "long",
        year: "numeric"
    }); // ej: "16 de junio de 2024"
}
