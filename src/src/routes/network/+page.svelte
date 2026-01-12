<script lang="ts">
    import { api } from "$lib/api";
    import { onMount } from "svelte";

    // We'll use D3 from CDN to avoid npm issues

    let container: HTMLDivElement;
    let loading = true;
    let error = "";

    onMount(async () => {
        try {
            const [contacts, relations] = await Promise.all([
                api("GET", "/contacts/"),
                api("GET", "/contacts/relations"),
            ]);

            if (!window.d3) {
                // Wait for script to load if not ready
                // But svelte:head script usually blocks?
                // We'll check again in a bit or assume it loads fast.
                // Actually, better to dynamically load logic or wait.
            }

            // Simple poll for D3
            const checkD3 = setInterval(() => {
                if ((window as any).d3) {
                    clearInterval(checkD3);
                    renderGraph(contacts, relations);
                    loading = false;
                }
            }, 100);
        } catch (e) {
            console.error(e);
            error = "Failed to load network data.";
            loading = false;
        }
    });

    function renderGraph(contacts: any[], relations: any[]) {
        const d3 = (window as any).d3;
        const width = container.clientWidth;
        const height = 800;

        const nodes = contacts.map((c) => ({
            id: c.id,
            name: c.first_name + " " + (c.last_name || ""),
            group: c.company || "Unknown",
            img: c.avatar,
        }));

        const links = relations.map((r) => ({
            source: r.source_id,
            target: r.target_id,
            type: r.type,
        }));

        const simulation = d3
            .forceSimulation(nodes)
            .force(
                "link",
                d3
                    .forceLink(links)
                    .id((d: any) => d.id)
                    .distance(150),
            )
            .force("charge", d3.forceManyBody().strength(-400))
            .force("center", d3.forceCenter(width / 2, height / 2))
            .force("collide", d3.forceCollide().radius(50));

        const svg = d3
            .select(container)
            .append("svg")
            .attr("width", width)
            .attr("height", height)
            .attr("viewBox", [0, 0, width, height])
            .call(
                d3.zoom().on("zoom", (event: any) => {
                    g.attr("transform", event.transform);
                }),
            );

        const g = svg.append("g");

        const link = g
            .append("g")
            .attr("stroke", "#cbd5e1")
            .attr("stroke-opacity", 0.6)
            .selectAll("line")
            .data(links)
            .join("line")
            .attr("stroke-width", 2);

        // Defs for images
        const defs = svg.append("defs");

        // Node groups
        const node = g
            .append("g")
            .selectAll("g")
            .data(nodes)
            .join("g")
            .attr("cursor", "pointer")
            .call(
                d3
                    .drag()
                    .on("start", dragstarted)
                    .on("drag", dragged)
                    .on("end", dragended),
            )
            .on("click", (event: any, d: any) => {
                window.location.href = `/contacts/${d.id}`;
            });

        // Node circles (background/border)
        node.append("circle")
            .attr("r", 25)
            .attr("fill", "#fff")
            .attr("stroke", (d: any) => (d.group ? "#4f46e5" : "#94a3b8"))
            .attr("stroke-width", 3)
            .transition()
            .duration(500)
            .attr("r", 30);

        // Images with Clip Path
        node.append("clipPath")
            .attr("id", (d: any) => `clip-${d.id}`)
            .append("circle")
            .attr("r", 28); // Slightly smaller than border

        node.append("image")
            .attr("xlink:href", (d: any) =>
                d.img
                    ? `http://localhost:8000/${d.img}`
                    : `https://api.dicebear.com/9.x/initials/svg?seed=${d.name}&backgroundColor=4f46e5&textColor=ffffff`,
            )
            .attr("x", -28)
            .attr("y", -28)
            .attr("width", 56)
            .attr("height", 56)
            .attr("clip-path", (d: any) => `url(#clip-${d.id})`)
            .style("pointer-events", "none");

        // Initials
        node.append("text")
            .text((d: any) => d.name[0])
            .attr("x", 0)
            .attr("y", 6)
            .attr("text-anchor", "middle")
            .attr("font-size", "14px")
            .attr("font-weight", "bold")
            .attr("fill", "#4f46e5")
            .style("pointer-events", "none");

        // Labels background
        node.append("rect")
            .attr("rx", 4)
            .attr("ry", 4)
            .attr("x", -50)
            .attr("y", 35)
            .attr("width", 100)
            .attr("height", 20)
            .attr("fill", "white")
            .attr("opacity", 0.8)
            .style("pointer-events", "none");

        // Labels
        node.append("text")
            .text((d: any) => d.name)
            .attr("x", 0)
            .attr("y", 48)
            .attr("text-anchor", "middle")
            .attr("fill", "#1e293b")
            .attr("font-size", "12px")
            .attr("font-weight", "500")
            .style("pointer-events", "none");

        // Link labels
        const linkLabel = g
            .append("g")
            .attr("class", "link-labels")
            .selectAll("text")
            .data(links)
            .enter()
            .append("text")
            .attr("text-anchor", "middle")
            .attr("font-size", "10px")
            .attr("fill", "#64748b")
            .attr("dy", -5)
            .text((d: any) => d.type);

        simulation.on("tick", () => {
            link.attr("x1", (d: any) => d.source.x)
                .attr("y1", (d: any) => d.source.y)
                .attr("x2", (d: any) => d.target.x)
                .attr("y2", (d: any) => d.target.y);

            node.attr("transform", (d: any) => `translate(${d.x},${d.y})`);

            linkLabel
                .attr("x", (d: any) => (d.source.x + d.target.x) / 2)
                .attr("y", (d: any) => (d.source.y + d.target.y) / 2);
        });

        function dragstarted(event: any) {
            if (!event.active) simulation.alphaTarget(0.3).restart();
            event.subject.fx = event.subject.x;
            event.subject.fy = event.subject.y;
        }

        function dragged(event: any) {
            event.subject.fx = event.x;
            event.subject.fy = event.y;
        }

        function dragended(event: any) {
            if (!event.active) simulation.alphaTarget(0);
            event.subject.fx = null;
            event.subject.fy = null;
        }
    }
</script>

<svelte:head>
    <script src="https://d3js.org/d3.v7.min.js"></script>
</svelte:head>

<div class="network-page">
    <div class="header">
        <h1>Network Graph</h1>
        <p>Explore your connections</p>
    </div>

    {#if loading}
        <div class="loading">Loading network...</div>
    {/if}

    {#if error}
        <div class="error">{error}</div>
    {/if}

    <div class="graph-container" bind:this={container}></div>
</div>

<style>
    .network-page {
        height: 100%;
        display: flex;
        flex-direction: column;
        padding: var(--spacing-lg);
    }

    .graph-container {
        flex: 1;
        background: var(--color-surface);
        border-radius: var(--radius-lg);
        box-shadow: var(--shadow-md);
        overflow: hidden;
        min-height: 600px;
    }

    .loading,
    .error {
        text-align: center;
        padding: 2rem;
    }

    .error {
        color: red;
    }
</style>
