<script lang="ts">
    // Force rebuild 2
    import { api } from "$lib/api";
    import { onMount, onDestroy } from "svelte";
    import { goto } from "$app/navigation";
    import { page } from "$app/stores";
    import { browser } from "$app/environment";
    
    let { children } = $props();

    let contacts = $state<any[]>([]);
    let newContact = $state({ first_name: "", last_name: "", email: "" });
    let searchQuery = $state("");
    
    let listWidth = $state(320);
    let isResizing = $state(false);

    // Sorting & Grouping
    type SortField = 'first_name' | 'last_name' | 'company' | 'created_at';
    type GroupField = 'none' | 'company' | 'job_title' | 'birth_month';
    
    let sortField = $state<SortField>('first_name');
    let sortDirection = $state<'asc' | 'desc'>('asc');
    let groupField = $state<GroupField>('none');

    let isDetailActive = $derived($page.params.id !== undefined);

    let filteredContacts = $derived(contacts.filter((c) => {
        const query = searchQuery.toLowerCase();
        return (
            c.first_name?.toLowerCase().includes(query) ||
            c.last_name?.toLowerCase().includes(query) ||
            c.email?.toLowerCase().includes(query) ||
            c.company?.toLowerCase().includes(query)
        );
    }).sort((a, b) => {
        let valA = (a[sortField] || "").toString().toLowerCase();
        let valB = (b[sortField] || "").toString().toLowerCase();
        
        if (sortField === 'created_at') {
             valA = new Date(a.created_at || 0).getTime();
             valB = new Date(b.created_at || 0).getTime();
        }

        if (valA < valB) return sortDirection === 'asc' ? -1 : 1;
        if (valA > valB) return sortDirection === 'asc' ? 1 : -1;
        return 0;
    }));
    
    // Grouping Logic
    let groupedContacts = $derived.by(() => {
        if (groupField === 'none') return null;
        
        const groups = new Map<string, any[]>();
        
        filteredContacts.forEach(c => {
             let key = "Other";
             if (groupField === 'company') key = c.company || "No Company";
             else if (groupField === 'job_title') key = c.job_title || "No Job Title";
             else if (groupField === 'birth_month') {
                 if (c.birthday) {
                     const date = new Date(c.birthday);
                     key = date.toLocaleString('default', { month: 'long' });
                 } else {
                     key = "Unknown";
                 }
             }
             
             if (!groups.has(key)) groups.set(key, []);
             groups.get(key)?.push(c);
        });
        
        // Sort groups alphabetically (except birth month needs logic, but alpha good enough for now)
        return Array.from(groups.entries()).sort((a, b) => a[0].localeCompare(b[0]));
    });

    function toggleSort(field: SortField) {
        if (sortField === field) {
            sortDirection = sortDirection === 'asc' ? 'desc' : 'asc';
        } else {
            sortField = field;
            sortDirection = 'asc';
        }
    }
    
    function setGroup(field: GroupField) {
        groupField = field;
    }

    function scrollToLetter(letter: string) {
        const firstMatch = filteredContacts.find(c => 
            (c.first_name || "").toUpperCase().startsWith(letter)
        );
        
        if (firstMatch) {
            const el = document.getElementById(`contact-${firstMatch.id}`);
            el?.scrollIntoView({ behavior: 'smooth', block: 'start' });
        }
    }

    onMount(loadContacts);

    async function loadContacts() {
        try {
            contacts = await api("GET", "/contacts/");
        } catch (e) {
            console.error(e);
        }
    }

    async function createContact() {
        try {
            const payload = { ...newContact };
            if (!payload.email) delete payload.email;
            if (!payload.last_name) delete payload.last_name;
            
            await api("POST", "/contacts/", payload);
            newContact = { first_name: "", last_name: "", email: "" };
            loadContacts();
        } catch (e) {
            alert("Failed to create contact");
        }
    }

    onMount(() => {
        loadContacts();
        if (browser) {
             const savedWidth = localStorage.getItem('contactListWidth');
             if (savedWidth) listWidth = parseInt(savedWidth);
        }
    });

    function startResize(e: MouseEvent) {
        isResizing = true;
        window.addEventListener('mousemove', handleMouseMove);
        window.addEventListener('mouseup', stopResize);
    }

    function handleMouseMove(e: MouseEvent) {
        if (isResizing) {
            // Constrain width
            const containerLeft = document.querySelector('.master-detail-container')?.getBoundingClientRect().left || 0;
            const newWidth = Math.max(250, Math.min(600, e.clientX - containerLeft));
            listWidth = newWidth;
            if (browser) localStorage.setItem('contactListWidth', String(newWidth));
        }
    }

    function stopResize() {
        isResizing = false;
        window.removeEventListener('mousemove', handleMouseMove);
        window.removeEventListener('mouseup', stopResize);
    }
    
    onDestroy(() => {
        if (typeof window !== 'undefined') {
            window.removeEventListener('mousemove', handleMouseMove);
            window.removeEventListener('mouseup', stopResize);
        }
    });
</script>

<div class="master-detail-container">
    <div class="list-pane" 
         class:hidden-mobile={isDetailActive} 
         style="width: {listWidth}px;">
        <div class="pane-header">
            <div class="header-top">
                <h2>Contacts</h2>
                <div class="header-actions">
                     <div class="sort-controls">
                         <select class="input small select-group" bind:value={sortField} title="Sort By">
                             <option value="first_name">Sort: First Name</option>
                             <option value="last_name">Sort: Last Name</option>
                             <option value="company">Sort: Company</option>
                             <option value="created_at">Sort: Recent</option>
                         </select>
                         <button 
                            class="btn-icon small" 
                            onclick={() => sortDirection = sortDirection === 'asc' ? 'desc' : 'asc'}
                            title={sortDirection === 'asc' ? 'Ascending' : 'Descending'}>
                            {sortDirection === 'asc' ? '↓' : '↑'}
                         </button>
                     </div>
                     <!-- Group Dropdown -->
                     <select class="input small select-group" bind:value={groupField} title="Group By">
                         <option value="none">Group: None</option>
                         <option value="company">Group: Company</option>
                         <option value="job_title">Group: Job</option>
                         <option value="birth_month">Group: Birthday</option>
                     </select>
                 </div>
            </div>
            
            <div class="controls">
                <input
                    type="text"
                    placeholder="Search..."
                    class="input search-input"
                    bind:value={searchQuery}
                />
            </div>
        </div>

        <div class="list-content-wrapper">
             <div class="contact-list">
                {#if filteredContacts.length === 0}
                    <div class="empty-list">
                         <p>No matches.</p>
                    </div>
                {:else if groupedContacts}
                    <!-- Grouped View -->
                    {#each groupedContacts as [groupName, groupList]}
                        <div class="group-header-row">
                            <span class="group-name">{groupName}</span>
                            <span class="group-count">{groupList.length}</span>
                        </div>
                        {#each groupList as contact}
                            <a href="/contacts/{contact.uuid || contact.id}" 
                               id="contact-{contact.id}"
                               class="contact-item" 
                               class:active={$page.params.id === (contact.uuid || contact.id).toString()}>
                                <div class="avatar-tiny">
                                    {contact.first_name[0]}
                                </div>
                                <div class="contact-info">
                                    <span class="name">{contact.first_name} {contact.last_name || ""}</span>
                                    <span class="company">{contact.company || contact.email || "—"}</span>
                                </div>
                            </a>
                        {/each}
                    {/each}
                {:else}
                    <!-- Flat View -->
                    {#each filteredContacts as contact}
                        <a href="/contacts/{contact.uuid || contact.id}" 
                           id="contact-{contact.id}"
                           class="contact-item" 
                           class:active={$page.params.id === (contact.uuid || contact.id).toString()}>
                            <div class="avatar-tiny">
                                {contact.first_name[0]}
                            </div>
                            <div class="contact-info">
                                <span class="name">{contact.first_name} {contact.last_name || ""}</span>
                                <span class="company">{contact.company || contact.email || "—"}</span>
                            </div>
                        </a>
                    {/each}
                {/if}
            </div>
            
            <!-- Alpha Sidebar (only show if not grouped?) -->
            {#if groupField === 'none'}
            <div class="alpha-sidebar">
                {#each "ABCDEFGHIJKLMNOPQRSTUVWXYZ".split('') as letter}
                    <button class="alpha-link" onclick={() => scrollToLetter(letter)}>{letter}</button>
                {/each}
            </div>
            {/if}
        </div>

        <div class="add-contact-section">
             <h3>Add New</h3>
             <div class="add-form">
                <input class="input small" placeholder="First Name" bind:value={newContact.first_name} />
                <input class="input small" placeholder="Last Name" bind:value={newContact.last_name} />
                <button onclick={createContact} class="btn small">Add</button>
             </div>
        </div>
    </div>
    
    <!-- Resizer Handle -->
    <div class="resizer" 
         class:hidden-mobile={isDetailActive}
         onmousedown={startResize}>
    </div>

    <!-- Detail Pane: Hidden on mobile if list is active (no ID) -->
    <div class="detail-pane" class:hidden-mobile={!isDetailActive}>
        {#if isDetailActive}
             <!-- Mobile Back Button -->
             <div class="mobile-nav">
                 <a href="/contacts" class="back-link">← Back to List</a>
             </div>
        {/if}
        {@render children()}
    </div>
</div>

<style>
    .master-detail-container {
        display: flex;
        height: 100%;
        overflow: hidden;
    }

    .list-pane {
        /* width set via style */
        border-right: 1px solid var(--color-border);
        display: flex;
        flex-direction: column;
        background: var(--color-bg);
        flex-shrink: 0;
    }
    
    .resizer {
        width: 5px;
        cursor: col-resize;
        /* transparent but hoverable, or slight visible line? */
        background: transparent;
        transition: background 0.2s;
        z-index: 10;
        flex-shrink: 0;
        margin-left: -2px; /* Overlap right border */
        margin-right: -2px;
    }
    
    .resizer:hover, .resizer:active {
        background: var(--color-primary);
        opacity: 0.5;
    }

    .detail-pane {
        flex: 1;
        overflow-y: auto;
        background: var(--color-bg);
        position: relative;
        color: var(--color-text-main); /* Ensure text is correct too */
    }
    
    :global([data-theme="dark"]) .detail-pane {
        background: var(--color-bg) !important; /* Force it */
    }

    .pane-header {
        padding: var(--spacing-md);
        border-bottom: 1px solid var(--color-border);
        background: var(--color-surface);
    }
    
    .pane-header h2 {
        margin-bottom: var(--spacing-sm);
        font-size: 1.25rem;
    }

    .search-input {
        width: 100%;
    }

    .header-top {
        display: flex;
        justify-content: space-between;
        align-items: center;
        margin-bottom: var(--spacing-sm);
    }
    
    .sort-controls {
        display: flex;
        gap: 0.25rem;
    }
    
    .btn-icon.small {
        font-size: 0.85rem;
        padding: 0.25rem;
        border-radius: var(--radius-sm);
        color: var(--color-text-muted);
        background: transparent;
        border: none;
        cursor: pointer;
    }
    
    .btn-icon.small:hover {
        background: var(--color-bg);
        color: var(--color-primary);
    }
    
    .btn-icon.active {
        color: var(--color-primary);
        background: var(--color-bg);
        font-weight: bold;
    }
    
    .header-actions {
        display: flex;
        gap: 0.5rem;
        align-items: center;
    }
    
    .select-group {
        border: 1px solid transparent; /* cleaner look */
        background: transparent;
        font-size: 0.8rem;
        padding: 0.25rem;
        color: var(--color-text-muted);
        cursor: pointer;
        width: auto;
        min-width: 0;
    }
    
    .select-group:hover, .select-group:focus {
        background: var(--color-bg);
        color: var(--color-text-main);
        border-radius: var(--radius-sm);
    }

    .list-content-wrapper {
        flex: 1;
        display: flex;
        overflow: hidden;
        position: relative;
    }

    .contact-list {
        flex: 1;
        overflow-y: auto;
        padding: 0; /* Clear padding, use item padding */
    }
    
    .group-header-row {
        position: sticky;
        top: 0;
        z-index: 5;
        background: var(--color-surface);
        border-bottom: 1px solid var(--color-border);
        padding: 0.25rem 0.5rem;
        font-size: 0.75rem;
        font-weight: 700;
        color: var(--color-text-muted);
        text-transform: uppercase;
        display: flex;
        justify-content: space-between;
        align-items: center;
        letter-spacing: 0.05em;
    }
    
    /* Ensure sticky works */
    .contact-list {
        position: relative;
    }

    /* Fixed Contact Item Styles */
    .contact-item {
        display: flex;
        align-items: center;
        gap: var(--spacing-md);
        padding: var(--spacing-md);
        border-bottom: 1px solid var(--color-border);
        color: var(--color-text-main);
        transition: background 0.1s;
        scroll-margin-top: 10px;
    }

    .contact-item:hover {
        background: #f8fafc;
        text-decoration: none;
    }
    
    /* Dark mode hover fix */
    :global([data-theme="dark"]) .contact-item:hover {
        background: #1e293b;
    }
    
    .alpha-sidebar {
        width: 24px;
        display: flex;
        flex-direction: column;
        align-items: center;
        padding: 4px 0;
        font-size: 0.65rem;
        color: var(--color-text-muted);
        background: var(--color-surface);
        border-left: 1px solid var(--color-border);
        overflow-y: auto;
        /* Hide scrollbar */
        scrollbar-width: none;
        -ms-overflow-style: none; 
    }
    
    .alpha-sidebar::-webkit-scrollbar { 
        display: none; 
    }
    
    .alpha-link {
        border: none;
        background: none;
        cursor: pointer;
        padding: 1px 0;
        color: inherit;
        font-family: inherit;
        line-height: 1.2;
        width: 100%;
        text-align: center;
    }
    
    .alpha-link:hover {
        color: var(--color-primary);
        font-weight: bold;
    }

    .contact-item.active {
        background: #eff6ff;
        border-left: 3px solid var(--color-primary);
    }

    :global([data-theme="dark"]) .contact-item.active {
        background: var(--color-primary-muted, #3730a3);
        border-left: 3px solid var(--color-primary-light, #a5b4fc);
    }

    .contact-info {
        display: flex;
        flex-direction: column;
        overflow: hidden;
    }

    .name {
        font-weight: 500;
        white-space: nowrap;
        overflow: hidden;
        text-overflow: ellipsis;
    }

    .company {
        font-size: 0.8rem;
        color: var(--color-text-muted);
        white-space: nowrap;
        overflow: hidden;
        text-overflow: ellipsis;
    }

    .avatar-tiny {
        width: 2.25rem;
        height: 2.25rem;
        background: #e0e7ff;
        color: var(--color-primary);
        border-radius: 50%;
        display: flex;
        align-items: center;
        justify-content: center;
        font-weight: 600;
        flex-shrink: 0;
    }

    .add-contact-section {
        padding: var(--spacing-md);
        border-top: 1px solid var(--color-border);
        background: var(--color-surface);
    }

    .add-contact-section h3 {
        font-size: 0.9rem;
        margin-bottom: var(--spacing-xs);
        color: var(--color-text-muted);
        text-transform: uppercase;
    }

    .add-form {
        display: flex;
        gap: var(--spacing-xs);
    }

    .input.small {
        font-size: 0.8rem;
        padding: 0.25rem 0.5rem;
    }

    .btn.small {
        font-size: 0.8rem;
        padding: 0.25rem 0.5rem;
    }

    .empty-list {
        padding: var(--spacing-xl);
        text-align: center;
        color: var(--color-text-muted);
    }

    .mobile-nav {
        display: none;
        padding: var(--spacing-md);
        border-bottom: 1px solid var(--color-border);
        background: #fff;
    }

    .back-link {
        color: var(--color-primary);
        font-weight: 500;
    }

    @media (max-width: 768px) {
        .list-pane {
            width: 100% !important; /* Force full width on mobile */
        }

        .list-pane.hidden-mobile {
            display: none !important;
        }
        
        .resizer {
            display: none !important;
        }

        .detail-pane.hidden-mobile {
            display: none !important;
        }
        
        .mobile-nav {
            display: block;
        }
    }
</style>
