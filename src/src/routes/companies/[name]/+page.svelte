<script lang="ts">
    import { page } from "$app/stores";
    import { api } from "$lib/api";
    import { onMount } from "svelte";

    let companyName = $page.params.name;
    let contacts: any[] = [];
    let loading = true;

    onMount(async () => {
        try {
            // Search contacts by query
            const all = await api(
                "GET",
                `/contacts/?q=${encodeURIComponent(companyName)}`,
            );
            // Exact match filter if needed, but API is fuzzy.
            // Filter client side to be safe if q matches name too.
            contacts = all.filter(
                (c: any) =>
                    c.company &&
                    c.company.toLowerCase() === companyName.toLowerCase(),
            );
        } catch (e) {
            console.error(e);
        } finally {
            loading = false;
        }
    });
</script>

<div class="company-detail">
    <div class="header card">
        <h1>{companyName}</h1>
        <p class="text-muted">Company Overview</p>
    </div>

    <div class="card">
        <h3>Contacts at {companyName}</h3>
        {#if loading}
            <p>Loading...</p>
        {:else if contacts.length === 0}
            <p>No contacts found for this company.</p>
        {:else}
            <table class="contact-table">
                <thead>
                    <tr>
                        <th>Name</th>
                        <th>Job Title</th>
                        <th>Email</th>
                    </tr>
                </thead>
                <tbody>
                    {#each contacts as contact}
                        <tr
                            onclick={() =>
                                (window.location.href = `/contacts/${contact.id}`)}
                            class="clickable"
                        >
                            <td>
                                <div class="name-cell">
                                    <div class="avatar-small">
                                        {contact.first_name[0]}
                                    </div>
                                    <span
                                        >{contact.first_name}
                                        {contact.last_name || ""}</span
                                    >
                                </div>
                            </td>
                            <td>{contact.job_title || "-"}</td>
                            <td>{contact.email || "-"}</td>
                        </tr>
                    {/each}
                </tbody>
            </table>
        {/if}
    </div>
</div>

<style>
    .company-detail {
        padding: var(--spacing-lg);
        height: 100%;
        background: var(--color-bg);
    }

    .header {
        margin-bottom: var(--spacing-lg);
        padding: var(--spacing-lg);
        background: var(--color-surface);
        border: 1px solid var(--color-border);
    }

    h1 {
        margin-bottom: 0.25rem;
    }

    .contact-table {
        width: 100%;
        border-collapse: collapse;
    }

    .contact-table th,
    .contact-table td {
        padding: var(--spacing-md);
        text-align: left;
        border-bottom: 1px solid var(--color-border);
    }

    .contact-table th {
        font-weight: 600;
        color: var(--color-text-muted);
        font-size: 0.85rem;
        text-transform: uppercase;
        letter-spacing: 0.05em;
    }

    .clickable {
        cursor: pointer;
    }

    .clickable:hover {
        background-color: var(--color-bg);
    }

    .name-cell {
        display: flex;
        align-items: center;
        gap: var(--spacing-md);
    }

    .avatar-small {
        width: 32px;
        height: 32px;
        background: #e0e7ff;
        color: var(--color-primary);
        border-radius: 50%;
        display: flex;
        align-items: center;
        justify-content: center;
        font-weight: 600;
        font-size: 0.9rem;
    }
</style>
