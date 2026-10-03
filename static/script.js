let charts = {};
let services = [];
let last = null;


const $ = id => document.getElementById(id);


const text = (id, value) => {
    if ($(id)) {
        $(id).textContent =
            value ?? "—";
    }
};


const num = (value, decimals = 2) => {

    return Number.isFinite(Number(value))
        ? Number(value).toFixed(decimals)
        : "0";

};


const pct = value => {

    return Number.isFinite(Number(value))
        ? Number(value).toFixed(1) + "%"
        : "—";

};


const pretty = value => {

    if (
        value === null ||
        value === undefined ||
        value === ""
    ) {
        return "—";
    }

    return String(value)
        .replaceAll("_", " ")
        .replace(
            /\b\w/g,
            c => c.toUpperCase()
        );

};


const esc = value => {

    return String(value ?? "")
        .replaceAll("&", "&amp;")
        .replaceAll("<", "&lt;")
        .replaceAll(">", "&gt;")
        .replaceAll('"', "&quot;")
        .replaceAll("'", "&#039;");

};


const date = (
    value,
    short = false
) => {

    if (!value) {
        return "—";
    }

    const d = new Date(value);

    if (isNaN(d)) {
        return "—";
    }

    return short
        ? d.toLocaleTimeString(
            [],
            {
                hour: "2-digit",
                minute: "2-digit"
            }
        )
        : d.toLocaleString();

};


async function api(
    url,
    options = {}
) {

    const response =
        await fetch(url, options);

    let data;

    try {

        data =
            await response.json();

    } catch {

        throw new Error(
            "Server returned an invalid response."
        );

    }

    if (!response.ok) {

        throw new Error(
            data.detail ||
            "Request failed."
        );

    }

    return data;
}


/* INITIALIZATION */

document.addEventListener(
    "DOMContentLoaded",
    () => {

        initTheme();

        setupWeights();

        setupQuery();

        setupExamples();

        $("optimizeButton").onclick =
            optimize;


        [
            "serviceSearch",
            "intentFilter",
            "complexityFilter",
            "serviceSort"
        ].forEach(id => {

            $(id).addEventListener(
                id === "serviceSearch"
                    ? "input"
                    : "change",
                renderRegistry
            );

        });


        $("resetRegistry").onclick =
            () => {

                $("serviceSearch").value = "";

                $("intentFilter").value =
                    "all";

                $("complexityFilter").value =
                    "all";

                $("serviceSort").value =
                    "name";

                renderRegistry();

            };


        $("themeToggle").onclick =
            toggleTheme;


        loadHealth();

        loadServices();

        loadStats();

        loadHistory();


        setInterval(
            () => {

                loadHealth();

                loadStats();

                loadHistory();

            },
            10000
        );

    }
);


/* THEME */

function initTheme() {

    const theme =
        localStorage.getItem(
            "sco-theme"
        );

    if (theme === "dark") {

        document.documentElement
            .dataset.theme =
            "dark";

    }

}


function toggleTheme() {

    const dark =
        document.documentElement
            .dataset.theme === "dark";

    document.documentElement
        .dataset.theme =
        dark ? "light" : "dark";

    localStorage.setItem(
        "sco-theme",
        dark ? "light" : "dark"
    );

    loadStats();

}


/* QUERY */

function setupQuery() {

    const input =
        $("queryInput");

    input.oninput =
        () => {

            text(
                "charCount",
                `${input.value.length} / 500`
            );

        };

}


function setupExamples() {

    document
        .querySelectorAll(
            ".example-query"
        )
        .forEach(button => {

            button.onclick =
                () => {

                    $("queryInput").value =
                        button.textContent.trim();

                    $("queryInput")
                        .dispatchEvent(
                            new Event("input")
                        );

                    $("queryInput").focus();

                };

        });

}


/* WEIGHTS */

function setupWeights() {

    const cost =
        $("costWeight");

    const latency =
        $("latencyWeight");


    function update(which) {

        let costValue =
            Number(cost.value);

        let latencyValue =
            Number(latency.value);


        if (which === "cost") {

            latencyValue =
                100 - costValue;

            latency.value =
                latencyValue;

        } else {

            costValue =
                100 - latencyValue;

            cost.value =
                costValue;

        }


        text(
            "costWeightValue",
            costValue + "%"
        );

        text(
            "latencyWeightValue",
            latencyValue + "%"
        );

        text(
            "costBalance",
            costValue + "%"
        );

        text(
            "speedBalance",
            latencyValue + "%"
        );


        $("balanceFill").style.width =
            costValue + "%";

    }


    cost.oninput =
        () => update("cost");

    latency.oninput =
        () => update("latency");


    update("cost");

}


/* OPTIMIZATION */

async function optimize() {

    const query =
        $("queryInput")
            .value
            .trim();


    if (query.length < 2) {

        showError(
            "Enter at least 2 characters."
        );

        return;

    }


    hideError();


    const button =
        $("optimizeButton");


    button.disabled = true;

    button.innerHTML =
        "Optimizing <span>…</span>";


    try {

        last =
            await api(
                "/optimize",
                {
                    method: "POST",

                    headers: {
                        "Content-Type":
                            "application/json"
                    },

                    body:
                        JSON.stringify({

                            query,

                            cost_weight:
                                Number(
                                    $("costWeight").value
                                ) / 100,

                            latency_weight:
                                Number(
                                    $("latencyWeight").value
                                ) / 100

                        })

                }
            );


        renderResult(last);

        loadStats();

        loadHistory();

    }

    catch (error) {

        showError(
            error.message
        );

    }

    finally {

        button.disabled = false;

        button.innerHTML =
            "Run optimization <span>↗</span>";

    }

}


/* RESULT */

function renderResult(data) {

    const classification =
        data.classification || {};

    text(
        "confidenceValue",
        pretty(
            classification.confidence
        )
    );

    text(
        "similarityValue",
        num(
            classification.similarity
        )
    );

    text(
        "intentValue",
        pretty(
            classification.intent
        )
    );

    text(
        "complexityValue",
        pretty(
            classification.complexity
        )
    );


    text(
        "resultNote",
        data.status === "optimized"
            ? "Decision generated"
            : "Low confidence"
    );


    const optimization =
        data.optimization;


    if (
        data.status !== "optimized" ||
        !optimization
    ) {

        text(
            "costSavedValue",
            "—"
        );

        text(
            "optimizationValue",
            "Not routed"
        );

        text(
            "selectedService",
            "Manual review recommended"
        );

        text(
            "routingReason",
            data.message ||
            "Semantic confidence is too low for automatic routing."
        );

        text(
            "decisionStatus",
            "Review required"
        );

        $("optimizationProgressBar")
            .style.width =
            "0%";

        renderMatches(
            classification.top_matches || []
        );

        clearAnalysis();

        return;

    }


    text(
        "costSavedValue",
        num(
            optimization.cost_saved
        )
    );


    text(
        "optimizationValue",
        pct(
            optimization.optimization_percentage
        )
    );


    text(
        "selectedService",
        optimization.selected_service
    );


    text(
        "routingReason",
        optimization.reason ||
        "Selected using weighted cost and latency optimization."
    );


    text(
        "decisionStatus",
        "Optimized route"
    );


    const improvement =
        Math.max(
            0,
            Math.min(
                100,
                Number(
                    optimization
                        .score_improvement_percentage ||
                    0
                )
            )
        );


    text(
        "optimizationProgress",
        pct(improvement)
    );


    $("optimizationProgressBar")
        .style.width =
        improvement + "%";


    renderMatches(
        classification.top_matches || []
    );


    renderScores(
        optimization.candidate_services ||
        optimization.service_scores ||
        []
    );


    renderBreakdown(
        optimization
    );


    drawServiceScoreChart(
        optimization.candidate_services ||
        []
    );

}


/* MATCHES */

function renderMatches(
    matches
) {

    const box =
        $("matchesContainer");


    if (!matches.length) {

        box.innerHTML =
            '<div class="empty">No semantic matches available.</div>';

        return;

    }


    box.innerHTML =
        matches
            .slice(0, 3)
            .map(
                (match, index) => `

                <article class="match">

                    <div class="match-top">

                        <span class="rank">
                            0${index + 1}
                        </span>

                        <span class="match-score">
                            ${num(match.similarity)}
                        </span>

                    </div>

                    <p>
                        ${esc(match.query)}
                    </p>

                    <small>
                        ${esc(
                            pretty(match.intent)
                        )}

                        ·

                        ${esc(
                            pretty(match.complexity)
                        )}

                        ·

                        ${esc(
                            match.preferred_service || ""
                        )}
                    </small>

                </article>

            `
            )
            .join("");

}


/* SERVICE SCORES */

function renderScores(
    services
) {

    const box =
        $("serviceScoresContainer");


    if (!services.length) {

        box.innerHTML =
            '<div class="empty">No candidate services available.</div>';

        return;

    }


    const maximum =
        Math.max(
            ...services.map(
                service =>
                    Number(
                        service.final_score ??
                        service.score ??
                        0
                    )
            ),
            0.001
        );


    box.innerHTML =
        services
            .map(
                service => {

                    const score =
                        Number(
                            service.final_score ??
                            service.score ??
                            0
                        );


                    const width =
                        score /
                        maximum *
                        100;


                    return `

                    <div class="score-item ${
                        service.selected
                            ? "selected"
                            : ""
                    }">

                        <div class="score-top">

                            <span>
                                ${esc(
                                    service.name ||
                                    service.service
                                )}
                            </span>

                            <span>

                                ${
                                    service.selected
                                        ? "<em>SELECTED</em> "
                                        : ""
                                }

                                ${num(
                                    score,
                                    3
                                )}

                            </span>

                        </div>

                        <div class="score-bar">

                            <i
                                style="width:${width}%"
                            ></i>

                        </div>

                    </div>

                    `;

                }
            )
            .join("");

}


/* BREAKDOWN */

function renderBreakdown(
    optimization
) {

    const breakdown =
        optimization.score_breakdown ||
        {};


    $("breakdownContainer")
        .innerHTML = `

        <div>
            <span>Cost weight</span>
            <b>
                ${pct(
                    Number(
                        breakdown.cost_weight || 0
                    ) * 100
                )}
            </b>
        </div>

        <div>
            <span>Latency weight</span>
            <b>
                ${pct(
                    Number(
                        breakdown.latency_weight || 0
                    ) * 100
                )}
            </b>
        </div>

        <div>
            <span>Selected score</span>
            <b>
                ${num(
                    breakdown.selected_final_score,
                    3
                )}
            </b>
        </div>

    `;

}


/* CLEAR */

function clearAnalysis() {

    $("serviceScoresContainer")
        .innerHTML =
        '<div class="empty">Optimization unavailable.</div>';


    $("breakdownContainer")
        .innerHTML = `

        <div>
            <span>Cost weight</span>
            <b>—</b>
        </div>

        <div>
            <span>Latency weight</span>
            <b>—</b>
        </div>

        <div>
            <span>Selected score</span>
            <b>—</b>
        </div>

    `;


    destroy(
        "serviceScoreChart"
    );

}


/* CHART OPTIONS */

function chartOptions(
    scales = true
) {

    const dark =
        document.documentElement
            .dataset.theme === "dark";


    const textColor =
        dark
            ? "#aab4c8"
            : "#78849a";


    const gridColor =
        dark
            ? "#29344a"
            : "#e8ebf2";


    return {

        responsive: true,

        maintainAspectRatio: false,

        plugins: {

            legend: {
                display: false
            },

            tooltip: {
                backgroundColor:
                    dark
                        ? "#0c1322"
                        : "#182236",

                padding: 10
            }

        },

        scales: scales
            ? {

                x: {

                    ticks: {
                        color: textColor,
                        font: {
                            size: 9
                        }
                    },

                    grid: {
                        color: gridColor
                    }

                },

                y: {

                    beginAtZero: true,

                    ticks: {
                        color: textColor,
                        font: {
                            size: 9
                        }
                    },

                    grid: {
                        color: gridColor
                    }

                }

            }

            : {}

    };

}


/* SERVICE SCORE CHART */

function drawServiceScoreChart(
    services
) {

    const canvas =
        $("serviceScoreChart");


    if (
        !canvas ||
        typeof Chart === "undefined"
    ) {
        return;
    }


    destroy(
        "serviceScoreChart"
    );


    const sorted =
        [...services]
            .sort(
                (a, b) =>
                    Number(
                        a.final_score ?? 0
                    ) -
                    Number(
                        b.final_score ?? 0
                    )
            );


    charts.serviceScoreChart =
        new Chart(
            canvas,
            {

                type: "bar",

                data: {

                    labels:
                        sorted.map(
                            x => x.name
                        ),

                    datasets: [

                        {

                            data:
                                sorted.map(
                                    x =>
                                        Number(
                                            x.final_score ?? 0
                                        )
                                ),

                            backgroundColor:
                                sorted.map(
                                    x =>
                                        x.selected
                                            ? "#28ad7f"
                                            : "#7868e8"
                                ),

                            borderRadius: 6

                        }

                    ]

                },

                options: {

                    ...chartOptions(true),

                    indexAxis: "y"

                }

            }
        );

}


/* HEALTH */

async function loadHealth() {

    try {

        const data =
            await api("/health");


        setStatus(
            "apiStatus",
            "apiDot",
            data.api
        );


        setStatus(
            "sideStatus",
            "sideDot",
            data.semantic_engine
        );


        $("sideLine").style.width =
            data.status === "healthy"
                ? "100%"
                : "45%";

    }

    catch {

        setStatus(
            "apiStatus",
            "apiDot",
            "error"
        );

        setStatus(
            "sideStatus",
            "sideDot",
            "error"
        );

    }

}


function setStatus(
    id,
    dotId,
    status
) {

    text(
        id,
        status === "ok"
            ? "Online"
            : status === "error"
                ? "Offline"
                : pretty(status)
    );


    $(dotId).className =
        "dot " +
        (
            status === "ok"
                ? "ok"
                : "error"
        );

}


/* SERVICES */

async function loadServices() {

    try {

        const data =
            await api("/services");


        services =
            Array.isArray(data)
                ? data
                : data.services || [];


        const intentSet =
            new Set();


        services.forEach(
            service => {

                (
                    service.supported_intents ||
                    []
                ).forEach(
                    intent =>
                        intentSet.add(intent)
                );

            }
        );


        $("intentFilter")
            .innerHTML =
                '<option value="all">All intents</option>' +

                [...intentSet]
                    .sort()
                    .map(
                        intent =>
                            `<option value="${esc(intent)}">
                                ${esc(pretty(intent))}
                            </option>`
                    )
                    .join("");


        renderRegistry();

    }

    catch {

        $("serviceRegistry")
            .innerHTML =
                '<div class="empty">Could not load service registry.</div>';

    }

}


/* REGISTRY */

function renderRegistry() {

    const search =
        $("serviceSearch")
            .value
            .toLowerCase()
            .trim();


    const intent =
        $("intentFilter").value;


    const complexity =
        $("complexityFilter").value;


    const sort =
        $("serviceSort").value;


    let filtered =
        services.filter(
            service => {

                const searchable =
                    `${service.name || ""} ${
                        (
                            service.capabilities ||
                            []
                        ).join(" ")
                    }`
                    .toLowerCase();


                const intents =
                    service.supported_intents ||
                    [];


                const complexities =
                    service.complexity ||
                    service.supported_complexities ||
                    [];


                return (

                    (!search ||
                        searchable.includes(search))

                    &&

                    (
                        intent === "all" ||
                        intents.includes(intent)
                    )

                    &&

                    (
                        complexity === "all" ||
                        complexities.includes(
                            complexity
                        )
                    )

                );

            }
        );


    filtered.sort(
        (a, b) => {

            if (sort === "cost-low") {

                return (
                    a.cost -
                    b.cost
                );

            }


            if (sort === "cost-high") {

                return (
                    b.cost -
                    a.cost
                );

            }


            if (sort === "latency-low") {

                return (
                    a.latency_ms -
                    b.latency_ms
                );

            }


            if (sort === "latency-high") {

                return (
                    b.latency_ms -
                    a.latency_ms
                );

            }


            return String(
                a.name
            ).localeCompare(
                String(b.name)
            );

        }
    );


    text(
        "registryCount",
        `${filtered.length} of ${services.length} services`
    );


    if (!filtered.length) {

        $("serviceRegistry")
            .innerHTML =
            '<div class="empty">No services match those filters.</div>';

        return;

    }


    $("serviceRegistry")
        .innerHTML =
        filtered
            .map(
                service => {

                    const tags = [

                        ...(service.supported_intents || []),

                        ...(
                            service.complexity ||
                            service.supported_complexities ||
                            []
                        )

                    ];


                    return `

                    <article class="registry-card">

                        <div class="registry-card-top">

                            <span class="registry-service-icon">
                                ${esc(
                                    String(
                                        service.name ||
                                        "S"
                                    )[0]
                                        .toUpperCase()
                                )}
                            </span>

                            <h3>
                                ${esc(service.name)}
                            </h3>

                        </div>


                        <div class="registry-info">

                            <div class="registry-stat">

                                <span>
                                    Estimated cost
                                </span>

                                <strong>
                                    ${num(
                                        service.cost
                                    )}
                                </strong>

                            </div>


                            <div class="registry-stat">

                                <span>
                                    Latency
                                </span>

                                <strong>
                                    ${num(
                                        service.latency_ms,
                                        0
                                    )}

                                    <small>
                                        ms
                                    </small>

                                </strong>

                            </div>

                        </div>


                        <div class="registry-tags">

                            ${
                                [...new Set(tags)]
                                    .slice(0, 7)
                                    .map(
                                        tag =>
                                            `<span class="registry-tag">
                                                ${esc(
                                                    pretty(tag)
                                                )}
                                            </span>`
                                    )
                                    .join("")
                            }

                        </div>

                    </article>

                    `;

                }
            )
            .join("");

}


/* STATISTICS */

async function loadStats() {

    try {

        const data =
            await api("/stats");


        text(
            "totalQueries",
            data.total_queries ?? 0
        );


        text(
            "totalCostSaved",
            num(
                data.total_cost_saved
            )
        );


        text(
            "averageOptimization",
            pct(
                data.average_optimization_percentage
            )
        );


        text(
            "averageLatencySaved",
            num(
                data.average_latency_saved_ms,
                0
            ) + " ms"
        );


        drawObject(
            "serviceUsageChart",
            data.service_usage || {},
            "bar"
        );


        drawObject(
            "confidenceChart",
            data.confidence_distribution || {},
            "doughnut"
        );


        drawTrend(
            data.optimization_trend || []
        );

    }

    catch (error) {

        console.warn(
            error.message
        );

    }

}


/* OBJECT CHART */

function drawObject(
    id,
    object,
    type
) {

    const canvas =
        $(id);


    if (
        !canvas ||
        typeof Chart === "undefined"
    ) {
        return;
    }


    destroy(id);


    charts[id] =
        new Chart(
            canvas,
            {

                type,

                data: {

                    labels:
                        Object.keys(object)
                            .map(pretty),

                    datasets: [

                        {

                            data:
                                Object.values(
                                    object
                                ),

                            backgroundColor:
                                type === "doughnut"

                                    ? [
                                        "#7161ec",
                                        "#35ae9e",
                                        "#4f8df7",
                                        "#e3ab4d",
                                        "#c777a6"
                                    ]

                                    : "#7666e9",

                            borderRadius: 6

                        }

                    ]

                },

                options:
                    chartOptions(
                        type !== "doughnut"
                    )

            }
        );

}


/* TREND */

function drawTrend(
    trend
) {

    const canvas =
        $("optimizationTrendChart");


    if (
        !canvas ||
        typeof Chart === "undefined"
    ) {
        return;
    }


    destroy(
        "optimizationTrendChart"
    );


    charts.optimizationTrendChart =
        new Chart(
            canvas,
            {

                type: "line",

                data: {

                    labels:
                        trend.map(
                            item =>
                                date(
                                    item.created_at,
                                    true
                                )
                        ),

                    datasets: [

                        {

                            data:
                                trend.map(
                                    item =>
                                        Number(
                                            item.optimization_percentage ||
                                            0
                                        )
                                ),

                            borderColor:
                                "#7464ef",

                            backgroundColor:
                                "rgba(116,100,239,.08)",

                            fill: true,

                            tension: .3,

                            pointRadius: 3

                        }

                    ]

                },

                options:
                    chartOptions(true)

            }
        );

}


/* HISTORY */

async function loadHistory() {

    try {

        const data =
            await api(
                "/history?limit=20"
            );


        renderHistory(
            Array.isArray(data)
                ? data
                : data.history || []
        );

    }

    catch (error) {

        console.warn(
            error.message
        );

    }

}


function renderHistory(
    history
) {

    const table =
        $("historyTable");


    if (!history.length) {

        table.innerHTML =
            `
            <tr>
                <td
                    colspan="6"
                    class="empty-table"
                >
                    No optimization history yet.
                </td>
            </tr>
            `;

        return;

    }


    table.innerHTML =
        history
            .map(
                item => `

                <tr>

                    <td>
                        ${esc(item.query)}
                    </td>

                    <td>
                        ${esc(
                            pretty(item.intent)
                        )}
                    </td>

                    <td>
                        ${esc(
                            item.selected_service ||
                            "—"
                        )}
                    </td>

                    <td>

                        <span class="confidence-badge">
                            ${esc(
                                pretty(
                                    item.confidence
                                )
                            )}
                        </span>

                    </td>

                    <td>
                        ${num(
                            item.cost_saved
                        )}
                    </td>

                    <td>
                        ${pct(
                            item.optimization_percentage
                        )}
                    </td>

                </tr>

                `
            )
            .join("");

}


/* CHART CLEANUP */

function destroy(id) {

    if (charts[id]) {

        charts[id].destroy();

        delete charts[id];

    }

}


/* ERRORS */

function showError(message) {

    $("errorMessage")
        .textContent =
        message;

    $("errorMessage")
        .classList
        .remove("hidden");

}


function hideError() {

    $("errorMessage")
        .classList
        .add("hidden");

}