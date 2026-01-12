<script lang="ts">
    import { page } from "$app/stores";
    import { api } from "$lib/api";
    import { token } from "$lib/stores/auth";
    import { onMount } from "svelte";
    import EditableText from "$lib/components/EditableText.svelte";
    import RelationManager from "$lib/components/RelationManager.svelte";
    import PreferencesEditor from "$lib/components/PreferencesEditor.svelte";
    import Combobox from "$lib/components/Combobox.svelte";
    import DeleteButton from "$lib/components/DeleteButton.svelte";

    let id = $page.params.id;
    let contact: any = null;
    let relations: any[] = [];
    let allCompanies: string[] = [];

    let newInteraction = {
        type: "note",
        content: "",
        date: new Date().toISOString().slice(0, 16),
    };
    let editingInteraction: any = null;
    let attachmentFile: FileList;
    let avatarFile: FileList;

    const API_URL = "http://localhost:8000";

    onMount(loadContact);

    async function loadContact() {
        try {
            contact = await api("GET", `/contacts/${id}`);
            if (contact && contact.interactions) {
                contact.interactions.sort(
                    (a: any, b: any) =>
                        new Date(b.date).getTime() - new Date(a.date).getTime(),
                );
            }
            if (contact && contact.id) {
                relations = await api(
                    "GET",
                    `/contacts/${contact.id}/relations`,
                );
            }

            // Fetch all companies
            const allContacts = await api("GET", "/contacts/");
            const companies = new Set(
                allContacts.map((c: any) => c.company).filter(Boolean),
            );
            allCompanies = Array.from(companies) as string[];
        } catch (e) {
            console.error(e);
        }
    }

    async function addInteraction() {
        try {
            // Default to current time if empty
            if (!newInteraction.date) {
                newInteraction.date = new Date().toISOString().slice(0, 16);
            }

            if (editingInteraction) {
                await api(
                    "PUT",
                    `/interactions/${editingInteraction.id}`,
                    newInteraction,
                );
                editingInteraction = null;
            } else {
                await api(
                    "POST",
                    `/interactions/?contact_id=${contact.id}`,
                    newInteraction,
                );
            }
            newInteraction = {
                type: "note",
                content: "",
                date: new Date().toISOString().slice(0, 16),
            };
            loadContact();
        } catch (e) {
            alert("Failed to save interaction");
        }
    }

    function editInteraction(interaction: any) {
        editingInteraction = interaction;
        newInteraction = {
            type: interaction.type,
            content: interaction.content,
            date: interaction.date
                ? interaction.date.slice(0, 16)
                : new Date().toISOString().slice(0, 16),
        };
    }

    let interactionToDelete: number | null = null;
    let deleteTimeout: any;

    async function deleteInteraction(interactionId: number) {
        try {
            await api("DELETE", `/interactions/${interactionId}`);
            loadContact();
        } catch (e) {
            alert("Failed to delete interaction");
        }
    }

    function cancelEditInteraction() {
        editingInteraction = null;
        newInteraction = {
            type: "note",
            content: "",
            date: new Date().toISOString().slice(0, 16),
        };
    }

    async function deleteContact() {
        try {
            await api("DELETE", `/contacts/${contact.id}`);
            window.location.href = "/contacts";
        } catch (e) {
            alert("Failed to delete contact");
        }
    }

    async function updateContact(updatedData: any) {
        try {
            // Check for company change to trigger auto-colleague logic
            const oldCompany = contact.company;
            const newCompany = updatedData.company;

            const {
                interactions,
                attachments,
                id: _id,
                user_id,
                created_at,
                updated_at,
                last_contacted_at,
                ...payload
            } = updatedData;

            contact = await api("PUT", `/contacts/${contact.id}`, payload);

            // Auto-Colleague Logic
            if (newCompany && newCompany !== oldCompany) {
                // 1. Find others at this company
                const allContacts = await api("GET", "/contacts/");
                const colleagues = allContacts.filter(
                    (c: any) => c.company === newCompany && c.id !== contact.id,
                );

                if (colleagues.length > 0) {
                    const confirmAdd = confirm(
                        `Found ${colleagues.length} other people at ${newCompany}. Add as colleagues?`,
                    );
                    if (confirmAdd) {
                        for (const colleague of colleagues) {
                            // Check if relation exists? Simplest to just try add
                            // RelationManager uses POST /contacts/{id}/relations
                            // We need to implement addRelation logic here or reuse component logic?
                            // Better: Use the API directly.
                            try {
                                await api(
                                    "POST",
                                    `/contacts/${contact.id}/relations`,
                                    {
                                        related_contact_id: colleague.id,
                                        relation_type: "Colleague",
                                    },
                                );
                            } catch (e) {}
                        }
                        // Reload relations
                        relations = await api(
                            "GET",
                            `/contacts/${contact.id}/relations`,
                        );
                    }
                }

                // 2. Handle Former Colleagues (Old Company)
                if (oldCompany) {
                    // Check existing "Colleague" relations
                    const oldColleagues = relations.filter(
                        (r: any) => r.relation_type === "Colleague",
                    );
                    if (oldColleagues.length > 0) {
                        const confirmMove = confirm(
                            `Mark existing colleagues from ${oldCompany} as "Former Colleague"?`,
                        );
                        if (confirmMove) {
                            for (const rel of oldColleagues) {
                                // Delete and re-add? Or Update? API supports DELETE/POST.
                                // Relation table might need ID to update.
                                // RelationManager list usually has relation ID.
                                if (rel.id) {
                                    await api(
                                        "DELETE",
                                        `/contacts/${contact.id}/relations/${rel.id}`,
                                    );
                                    await api(
                                        "POST",
                                        `/contacts/${contact.id}/relations`,
                                        {
                                            related_contact_id:
                                                rel.related_contact_id,
                                            relation_type: "Former Colleague",
                                        },
                                    );
                                }
                            }
                            relations = await api(
                                "GET",
                                `/contacts/${contact.id}/relations`,
                            );
                        }
                    }
                }
            }
        } catch (e) {
            console.error(e);
            alert("Failed to update");
        }
    }

    async function uploadAttachment(files: FileList) {
        if (!files || files.length === 0) return;
        const file = files[0];
        const formData = new FormData();
        formData.append("file", file);

        try {
            const t = $token;
            const res = await fetch(`${API_URL}/attachments/${contact.id}`, {
                method: "POST",
                headers: {
                    Authorization: `Bearer ${t}`,
                },
                body: formData,
            });
            if (!res.ok) throw new Error("Upload failed");
            loadContact();
        } catch (e) {
            alert("Upload failed");
        }
    }

    async function uploadAvatar(files: FileList) {
        if (!files || files.length === 0) return;
        const file = files[0];
        const formData = new FormData();
        formData.append("file", file);

        try {
            const t = $token;
            const res = await fetch(`${API_URL}/attachments/${contact.id}`, {
                method: "POST",
                headers: {
                    Authorization: `Bearer ${t}`,
                },
                body: formData,
            });
            if (!res.ok) throw new Error("Upload failed");
            const attachment = await res.json();
            await updateContact({ ...contact, avatar: attachment.file_path });
        } catch (e) {
            alert("Avatar upload failed");
        }
    }

    async function deleteAttachment(attId: number) {
        try {
            await api("DELETE", `/attachments/${attId}`);
            loadContact();
        } catch (e) {
            alert("Delete failed");
        }
    }
</script>

{#if contact}
    <div class="container contact-detail">
        <div class="profile-header card">
            <div class="profile-info">
                <div class="avatar-container">
                    <img
                        src={contact.avatar
                            ? `${API_URL}/${contact.avatar}`
                            : `https://api.dicebear.com/9.x/initials/svg?seed=${contact.first_name} ${contact.last_name || ""}&backgroundColor=4f46e5&textColor=ffffff`}
                        alt="avatar"
                        class="avatar-large"
                    />
                    <label class="avatar-upload-btn">
                        📷
                        <input
                            type="file"
                            accept="image/*"
                            style="display: none;"
                            bind:files={avatarFile}
                            onchange={() => uploadAvatar(avatarFile)}
                        />
                    </label>
                </div>
                <div>
                    <!-- Inline Edit Name -->
                    <div class="name-edit-row">
                        <EditableText
                            bind:value={contact.first_name}
                            class="h1-style"
                            onSave={(val) =>
                                updateContact({ ...contact, first_name: val })}
                        />
                        <EditableText
                            bind:value={contact.last_name}
                            class="h1-style"
                            placeholder="Last Name"
                            onSave={(val) =>
                                updateContact({ ...contact, last_name: val })}
                        />
                    </div>
                    <p class="text-muted">
                        {contact.email || "No email"}
                    </p>
                    <div class="subtitle-edit">
                        <EditableText
                            bind:value={contact.job_title}
                            placeholder="Job Title"
                            onSave={(val) =>
                                updateContact({ ...contact, job_title: val })}
                        />
                        <span class="muted-at">at</span>
                        <div class="company-selector">
                            <Combobox
                                bind:value={contact.company}
                                options={allCompanies}
                                placeholder="Company"
                                onSave={(val) =>
                                    updateContact({ ...contact, company: val })}
                            />
                        </div>
                        {#if contact.company}
                            <a
                                href="/companies/{contact.company}"
                                class="muted-at hover-link small-link">↗</a
                            >
                        {/if}
                    </div>
                </div>
            </div>

            <div class="profile-actions">
                <DeleteButton
                    label="Delete Contact"
                    class="btn danger small"
                    onConfirm={deleteContact}
                />
            </div>
        </div>

        <div class="content-columns">
            <div class="left-col">
                <div class="card info-card">
                    <h3>At a Glance</h3>

                    <div class="info-row">
                        <span class="label">Cadence (Days)</span>
                        <EditableText
                            value={contact.cadence?.toString()}
                            placeholder="Set cadence"
                            onSave={(val) => {
                                const num = parseInt(val);
                                if (!isNaN(num))
                                    updateContact({ ...contact, cadence: num });
                            }}
                        />
                    </div>

                    <div class="info-row">
                        <span class="label">Phone</span>
                        <EditableText
                            bind:value={contact.phone}
                            placeholder="Add phone"
                            onSave={(val) =>
                                updateContact({ ...contact, phone: val })}
                        />
                    </div>

                    <div class="info-row">
                        <span class="label">Birthday (YYYY-MM-DD)</span>
                        <EditableText
                            value={contact.birthday
                                ? new Date(contact.birthday)
                                      .toISOString()
                                      .split("T")[0]
                                : ""}
                            placeholder="Add birthday"
                            onSave={(val) => {
                                if (val)
                                    updateContact({
                                        ...contact,
                                        birthday: new Date(val).toISOString(),
                                    });
                            }}
                        />
                    </div>

                    <div class="info-row">
                        <span class="label">Website</span>
                        <EditableText
                            bind:value={contact.website}
                            placeholder="Add website"
                            onSave={(val) =>
                                updateContact({ ...contact, website: val })}
                        />
                        {#if contact.website}
                            <a
                                href={contact.website}
                                target="_blank"
                                class="small-link">Visit ↗</a
                            >
                        {/if}
                    </div>

                    <div class="info-row">
                        <span class="label">Address</span>
                        <EditableText
                            bind:value={contact.address}
                            placeholder="Add address"
                            onSave={(val) =>
                                updateContact({ ...contact, address: val })}
                        />
                    </div>

                    <div class="info-row">
                        <span class="label">Last Contact</span>
                        <span
                            >{contact.last_contacted_at
                                ? new Date(
                                      contact.last_contacted_at,
                                  ).toLocaleDateString()
                                : "Never"}</span
                        >
                    </div>

                    <div class="info-section-divider"></div>

                    <!-- Bio -->
                    <div class="info-row no-border">
                        <span class="label">Bio</span>
                        <EditableText
                            bind:value={contact.bio}
                            placeholder="Add a bio..."
                            multiline={true}
                            onSave={(val) =>
                                updateContact({ ...contact, bio: val })}
                        />
                    </div>

                    <div class="info-section-divider"></div>

                    <!-- Relations and Preferences merged here -->
                    <RelationManager contactId={contact.id} bind:relations />

                    <div class="spacer-md"></div>

                    <PreferencesEditor
                        bind:preferences={contact.preferences}
                        onSave={(prefs) =>
                            updateContact({ ...contact, preferences: prefs })}
                    />
                </div>

                <div class="card attachments-card">
                    <h3>Attachments</h3>
                    {#if contact.attachments && contact.attachments.length > 0}
                        <ul class="attachment-list">
                            {#each contact.attachments as att}
                                <li>
                                    <a
                                        href={`${API_URL}/${att.file_path}`}
                                        target="_blank">{att.filename}</a
                                    >
                                    <DeleteButton
                                        label="×"
                                        class="btn-icon danger"
                                        confirmClass="btn small danger"
                                        onConfirm={() =>
                                            deleteAttachment(att.id)}
                                    />
                                </li>
                            {/each}
                        </ul>
                    {:else}
                        <p class="text-muted small">No attachments.</p>
                    {/if}
                    <div class="upload-zone">
                        <label class="btn secondary small">
                            Choose File
                            <input
                                type="file"
                                id="att-input"
                                style="display: none;"
                                bind:files={attachmentFile}
                                onchange={() =>
                                    uploadAttachment(attachmentFile)}
                            />
                        </label>
                    </div>
                </div>
            </div>

            <div class="right-col">
                <div class="card interaction-form-card">
                    <div class="form-header">
                        <h3>
                            {editingInteraction
                                ? "Edit Interaction"
                                : "Add Interaction"}
                        </h3>
                        {#if editingInteraction}
                            <button
                                class="btn small secondary"
                                onclick={cancelEditInteraction}>Cancel</button
                            >
                        {/if}
                    </div>

                    <div class="form-group">
                        <textarea
                            bind:value={newInteraction.content}
                            class="input textarea"
                            placeholder="Add a note, meeting summary, or call log..."
                        ></textarea>
                    </div>

                    <div class="actions-row space-between">
                        <div class="type-selector">
                            <label>
                                <input
                                    type="radio"
                                    value="note"
                                    bind:group={newInteraction.type}
                                />
                                <span class="badge note">Note</span>
                            </label>
                            <label>
                                <input
                                    type="radio"
                                    value="meeting"
                                    bind:group={newInteraction.type}
                                />
                                <span class="badge meeting">Meeting</span>
                            </label>
                            <label>
                                <input
                                    type="radio"
                                    value="call"
                                    bind:group={newInteraction.type}
                                />
                                <span class="badge call">Call</span>
                            </label>
                        </div>

                        <div class="date-picker">
                            <input
                                type="datetime-local"
                                class="input small"
                                bind:value={newInteraction.date}
                            />
                        </div>

                        <button class="btn primary" onclick={addInteraction}>
                            {editingInteraction ? "Save Changes" : "Add Note"}
                        </button>
                    </div>
                </div>

                <div class="timeline-section">
                    <h3>Timeline</h3>
                    {#if contact.interactions.length === 0}
                        <div class="empty-timeline">
                            <p>No interactions yet.</p>
                        </div>
                    {:else}
                        <div class="timeline">
                            {#each contact.interactions as interaction}
                                <div class="timeline-item">
                                    <div class="timeline-marker"></div>
                                    <div class="timeline-content card">
                                        <div class="timeline-header">
                                            <div class="flex-gap">
                                                <span
                                                    class="type-badge {interaction.type}"
                                                    >{interaction.type}</span
                                                >
                                                <span class="date"
                                                    >{(
                                                        interaction.date ||
                                                        interaction.created_at ||
                                                        ""
                                                    )
                                                        .toString()
                                                        .slice(0, 16)
                                                        .replace(
                                                            "T",
                                                            " ",
                                                        )}</span
                                                >
                                            </div>
                                            <div class="interaction-actions">
                                                <button
                                                    type="button"
                                                    class="btn small secondary"
                                                    onclick={(e) => {
                                                        e.stopPropagation();
                                                        e.preventDefault();
                                                        editInteraction(
                                                            interaction,
                                                        );
                                                    }}>Edit</button
                                                >
                                                <DeleteButton
                                                    label="Delete"
                                                    class="btn small danger"
                                                    onConfirm={() =>
                                                        deleteInteraction(
                                                            interaction.id,
                                                        )}
                                                />
                                            </div>
                                        </div>
                                        <p>{interaction.content}</p>
                                    </div>
                                </div>
                            {/each}
                        </div>
                    {/if}
                </div>
            </div>
        </div>
    </div>
{:else}
    <div class="loading-state">
        <p>Loading contact profile...</p>
    </div>
{/if}

<style>
    .contact-detail {
        /* No max-width, full pane width */
        height: 100%;
        color: var(--color-text-main);
    }

    .name-edit-row {
        display: flex;
        gap: 0.5rem;
        align-items: center;
        margin-bottom: 0.25rem;
    }

    /* Target the EditableText internal display specifically using !global or deep selector if needed, 
       but here we can just target the passed class */
    :global(.h1-style .display-text),
    :global(.h1-style .input-edit) {
        font-size: 1.5rem !important;
        font-weight: 600;
        margin: 0;
        padding: 0;
        line-height: 1.2;
        color: var(--color-text-main);
    }

    .card {
        background: var(--color-surface);
        border: 1px solid var(--color-border);
    }

    .subtitle-edit {
        display: flex;
        gap: 0.5rem;
        align-items: center;
        color: var(--color-text-muted);
        font-size: 0.9rem;
        flex-wrap: wrap;
    }

    .muted-at {
        color: var(--color-text-muted);
    }

    .company-selector {
        min-width: 200px;
    }

    .small-link {
        font-size: 0.75rem;
        margin-left: 0.5rem;
    }

    .profile-header {
        display: flex;
        justify-content: space-between;
        align-items: center;
        padding: var(--spacing-xl);
        margin-bottom: var(--spacing-lg);
        background: var(--color-surface);
        border-radius: var(--radius-lg);
        box-shadow: var(--shadow-sm);
        border: 1px solid var(--color-border);
    }

    .avatar-container {
        position: relative;
    }

    .avatar-upload-btn {
        position: absolute;
        bottom: 0;
        right: 0;
        background: var(--color-surface);
        border: 1px solid var(--color-border);
        border-radius: 50%;
        width: 24px;
        height: 24px;
        display: flex;
        align-items: center;
        justify-content: center;
        font-size: 12px;
        cursor: pointer;
        color: var(--color-text-main);
    }

    .profile-info {
        display: flex;
        align-items: center;
        gap: var(--spacing-lg);
    }

    .avatar-large {
        width: 80px;
        height: 80px;
        border-radius: 50%;
        box-shadow: var(--shadow-sm);
        object-fit: cover;
    }

    .profile-info h1 {
        margin-bottom: 0.25rem;
        font-size: 1.5rem;
    }

    .hover-link:hover {
        text-decoration: underline;
        color: var(--color-primary);
        cursor: pointer;
    }
    .info-section-divider {
        height: 1px;
        background: var(--color-border);
        margin: var(--spacing-md) 0;
    }

    .spacer-md {
        height: var(--spacing-md);
    }

    .no-border {
        border-bottom: none !important;
    }

    .text-muted {
        color: var(--color-text-muted);
    }

    .text-secondary {
        font-size: 0.9rem;
        color: #64748b;
    }

    .profile-actions {
        display: flex;
        gap: var(--spacing-sm);
    }

    /* Layout Utilities */
    /* Layout Utilities */
    .container {
        max-width: 1600px; /* Wider for better split view on large screens */
        margin: 0 auto;
        padding: var(--spacing-lg); /* Consistent padding */
        height: 100%; /* Ensure full height */
    }

    .content-columns {
        display: grid;
        grid-template-columns: 1fr 1fr; /* Equal columns */
        gap: var(--spacing-xl); /* Larger gap for better separation */
        align-items: start; /* Prevent stretching */
    }

    .info-card,
    .attachments-card {
        margin-bottom: var(--spacing-lg);
    }

    .info-row {
        margin-bottom: var(--spacing-md);
        border-bottom: 1px solid var(--color-border);
        padding-bottom: var(--spacing-sm);
    }

    .info-row:last-child {
        border-bottom: none;
    }

    .label {
        display: block;
        font-size: 0.75rem;
        text-transform: uppercase;
        letter-spacing: 0.05em;
        color: var(--color-text-muted);
        margin-bottom: 0.25rem;
        font-weight: 600;
    }

    .value-edit {
        display: flex;
        justify-content: space-between;
        align-items: center;
        gap: 0.5rem;
    }

    .value-edit span,
    .value-edit a {
        word-break: break-all;
    }

    .small {
        font-size: 0.75rem;
        padding: 0.25rem 0.5rem;
    }

    .btn-icon.danger {
        color: red;
        border: none;
        background: none;
        cursor: pointer;
    }

    .form-group {
        margin-bottom: var(--spacing-md);
    }

    .textarea {
        min-height: 100px;
        resize: vertical;
    }

    .form-header {
        display: flex;
        justify-content: space-between;
        align-items: center;
        margin-bottom: var(--spacing-md);
    }

    .actions-row {
        display: flex;
        gap: 0.5rem;
        align-items: center;
    }

    .actions-row.space-between {
        justify-content: space-between;
    }

    .timeline {
        position: relative;
        padding-left: 2rem;
    }

    .timeline::before {
        content: "";
        position: absolute;
        left: 0;
        top: 0;
        bottom: 0;
        width: 2px;
        background: var(--color-border);
    }

    .timeline-item {
        position: relative;
        margin-bottom: var(--spacing-lg);
    }

    .timeline-marker {
        position: absolute;
        left: -2.35rem; /* Adjust based on padding and border */
        top: 1rem;
        width: 12px;
        height: 12px;
        border-radius: 50%;
        background: var(--color-primary);
        border: 2px solid var(--color-bg);
        box-shadow: 0 0 0 2px var(--color-primary);
    }

    .timeline-content {
        padding: var(--spacing-md);
    }

    .timeline-header {
        display: flex;
        justify-content: space-between;
        align-items: center;
        margin-bottom: var(--spacing-sm);
    }

    .flex-gap {
        display: flex;
        align-items: center;
        gap: 0.5rem;
    }

    .type-selector {
        display: flex;
        gap: 0.5rem;
    }

    .type-selector label {
        cursor: pointer;
    }

    .type-selector input {
        display: none;
    }

    .badge {
        font-size: 0.8rem;
        padding: 0.25rem 0.6rem;
        border-radius: 20px;
        transition: all 0.2s;
        border: 1px solid transparent;
        opacity: 0.6;
    }

    .type-selector input:checked + .badge {
        opacity: 1;
        border-color: currentColor;
        font-weight: 700;
        transform: scale(1.05);
    }

    .type-badge {
        font-size: 0.75rem;
        text-transform: uppercase;
        padding: 0.15rem 0.5rem;
        border-radius: 4px;
        font-weight: 600;
    }

    .badge.note,
    .type-badge.note {
        background: rgba(14, 165, 233, 0.15);
        color: #0ea5e9;
    }
    :global([data-theme="dark"]) .badge.note,
    :global([data-theme="dark"]) .type-badge.note {
        background: rgba(14, 165, 233, 0.2);
        color: #38bdf8;
    }

    .badge.meeting,
    .type-badge.meeting {
        background: rgba(192, 38, 211, 0.15);
        color: #c026d3;
    }
    :global([data-theme="dark"]) .badge.meeting,
    :global([data-theme="dark"]) .type-badge.meeting {
        background: rgba(216, 180, 254, 0.15);
        color: #e879f9;
    }

    .badge.call,
    .type-badge.call {
        background: rgba(34, 197, 94, 0.15);
        color: #16a34a;
    }
    :global([data-theme="dark"]) .badge.call,
    :global([data-theme="dark"]) .type-badge.call {
        background: rgba(74, 222, 128, 0.15);
        color: #4ade80;
    }

    .date {
        font-size: 0.85rem;
        color: var(--color-text-muted);
    }

    .interaction-actions {
        display: flex;
        gap: 0.5rem;
    }

    .loading-state {
        text-align: center;
        padding: 4rem;
    }
</style>
