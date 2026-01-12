<script lang="ts">
    import { api } from "$lib/api";
    import { onMount } from "svelte";

    let dueContacts: any[] = [];
    let loading = true;

    onMount(loadDueContacts);

    async function loadDueContacts() {
        try {
            dueContacts = await api("GET", "/review/due");
        } catch (e) {
            console.error(e);
        } finally {
            loading = false;
        }
    }

    async function markReviewed(contact: any) {
        try {
            await api("POST", `/interactions/?contact_id=${contact.id}`, {
                type: "note",
                content: contact.reviewNote || "Marked as reviewed",
                date: new Date().toISOString(),
            });
            // Optimistically remove from list
            dueContacts = dueContacts.filter((c) => c.id !== contact.id);
        } catch (e) {
            alert("Failed to update");
        }
    }
</script>

<div class="container">
    <div class="header">
        <h1>Welcome Home</h1>
        <p class="text-muted">Here are the people you should reconnect with.</p>
    </div>

    <div class="review-section">
        {#if loading}
            <div class="loading-state">
                <div class="spinner"></div>
                <p>Finding friends...</p>
            </div>
        {:else if dueContacts.length === 0}
            <div class="empty-state card">
                <div class="illustration">🎉</div>
                <h3>All caught up!</h3>
                <p>
                    You're a relationship superhero. No pending reviews for
                    today.
                </p>
                <a href="/contacts" class="btn secondary">View All Contacts</a>
            </div>
        {:else}
            <div class="grid">
                {#each dueContacts as contact}
                    <div class="card contact-card">
                        <div class="card-header">
                            <div class="avatar-placeholder">
                                {contact.first_name[0]}
                            </div>
                            <div>
                                <h3>
                                    {contact.first_name}
                                    {contact.last_name || ""}
                                </h3>
                                <p class="subtitle">
                                    Last contacted: {contact.last_contacted_at
                                        ? new Date(
                                              contact.last_contacted_at,
                                          ).toLocaleDateString()
                                        : "Never"}
                                </p>
                            </div>
                        </div>

                        <div class="quick-review">
                            <textarea
                                placeholder="What's the update?"
                                class="input review-input"
                                bind:value={contact.reviewNote}
                                onkeydown={(e) => {
                                    if (
                                        e.key === "Enter" &&
                                        (e.ctrlKey || e.metaKey)
                                    ) {
                                        markReviewed(contact);
                                    }
                                }}
                            ></textarea>
                            <div class="card-actions">
                                <button
                                    onclick={() => markReviewed(contact)}
                                    class="btn"
                                    disabled={loading}
                                >
                                    Log & Complete
                                </button>
                                <a
                                    href={`/contacts/${contact.id}`}
                                    class="btn secondary icon-only"
                                    title="View Profile"
                                >
                                    ➜
                                </a>
                            </div>
                        </div>
                    </div>
                {/each}
            </div>
        {/if}
    </div>
</div>

<style>
    .header {
        margin-bottom: var(--spacing-xl);
    }

    .text-muted {
        color: var(--color-text-muted);
    }

    .grid {
        display: grid;
        grid-template-columns: repeat(auto-fill, minmax(300px, 1fr));
        gap: var(--spacing-lg);
    }

    .contact-card {
        display: flex;
        flex-direction: column;
        justify-content: space-between;
        transition:
            transform 0.2s,
            box-shadow 0.2s;
    }

    .contact-card:hover {
        transform: translateY(-2px);
        box-shadow: var(--shadow-md);
    }

    .card-header {
        display: flex;
        align-items: center;
        gap: var(--spacing-md);
        margin-bottom: var(--spacing-lg);
    }

    .avatar-placeholder {
        width: 48px;
        height: 48px;
        background: var(--color-primary);
        color: white;
        border-radius: 50%;
        display: flex;
        align-items: center;
        justify-content: center;
        font-weight: 600;
        font-size: 1.25rem;
    }

    .card-header h3 {
        margin-bottom: 0;
        font-size: 1.1rem;
    }

    .subtitle {
        color: var(--color-text-muted);
        font-size: 0.85rem;
    }

    .card-actions {
        display: flex;
        gap: var(--spacing-sm);
        margin-top: 0.5rem;
    }

    .card-actions .btn {
        flex: 1;
    }

    .icon-only {
        flex: 0 0 3rem;
        font-size: 1.2rem;
        padding: 0;
    }

    .quick-review {
        flex: 1;
        display: flex;
        flex-direction: column;
    }

    .review-input {
        width: 100%;
        resize: vertical;
        min-height: 80px;
        margin-bottom: var(--spacing-xs);
        font-size: 0.9rem;
    }

    .empty-state {
        text-align: center;
        padding: 4rem 2rem;
        display: flex;
        flex-direction: column;
        align-items: center;
        gap: var(--spacing-md);
    }

    .illustration {
        font-size: 3rem;
        margin-bottom: var(--spacing-sm);
    }

    .loading-state {
        text-align: center;
        padding: 4rem;
        color: var(--color-text-muted);
    }

    .spinner {
        width: 24px;
        height: 24px;
        border: 3px solid var(--color-border);
        border-top-color: var(--color-primary);
        border-radius: 50%;
        margin: 0 auto 1rem;
        animation: spin 1s linear infinite;
    }

    @keyframes spin {
        to {
            transform: rotate(360deg);
        }
    }
</style>
