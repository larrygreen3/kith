<script lang="ts">
    import { api } from "$lib/api";
    import { onMount } from "svelte";
    import { page } from "$app/stores";

    let { children } = $props();

    let companies = $state<{ name: string; count: number }[]>([]);
    let searchQuery = $state("");
    let isDetailActive = $derived($page.params.name !== undefined);
    
    // Sort State
    let sortMode = $state<"alpha" | "count">("alpha");
    let sortDirection = $state<"asc" | "desc">("asc");

    let filteredCompanies = $derived(
        companies.filter(c => 
            c.name.toLowerCase().includes(searchQuery.toLowerCase())
        ).sort((a,b) => {
             if (sortMode === 'count') {
                 return sortDirection === 'asc' ? a.count - b.count : b.count - a.count;
             }
             // Alpha
             return sortDirection === 'asc' ? a.name.localeCompare(b.name) : b.name.localeCompare(a.name);
        })
    );
    
    // Alpha Quicklinks
    let alphaGroups = $derived.by(() => {
        const groups = new Set<string>();
        companies.forEach(c => {
             const char = c.name.charAt(0).toUpperCase();
             if (/[A-Z]/.test(char)) groups.add(char);
             else groups.add("#");
        });
        return Array.from(groups).sort();
    });
    
    function scrollToLetter(letter: string) {
        const el = document.getElementById(`group-${letter}`);
        if (el) el.scrollIntoView({ behavior: 'smooth' });
    }

    onMount(async () => {
        try {
            const contacts = await api("GET", "/contacts/");
            const companyMap = new Map<string, number>();
            
            contacts.forEach((c: any) => {
                if (c.company) {
                    companyMap.set(c.company, (companyMap.get(c.company) || 0) + 1);
                }
            });

            companies = Array.from(companyMap.entries())
                .map(([name, count]) => ({ name, count }));
        } catch (e) {
            console.error(e);
        }
    });
</script>

<div class="master-detail-container">
    <div class="list-pane" class:hidden-mobile={isDetailActive}>
        <div class="pane-header">
            <h2>Companies</h2>
            <div class="controls-row">
                 <input
                    type="text"
                    placeholder="Search companies..."
                    class="input search-input"
                    bind:value={searchQuery}
                 />
                 <button 
                    class="btn-icon" 
                    onclick={() => {
                        if (sortMode === 'alpha') sortDirection = sortDirection === 'asc' ? 'desc' : 'asc';
                        else { sortMode = 'alpha'; sortDirection = 'asc'; }
                    }}
                    title="Sort Alphabetically"
                 >
                    Aa {sortMode === 'alpha' ? (sortDirection === 'asc' ? '↓' : '↑') : ''}
                 </button>
                 <button 
                    class="btn-icon" 
                    onclick={() => {
                        if (sortMode === 'count') sortDirection = sortDirection === 'asc' ? 'desc' : 'asc';
                        else { sortMode = 'count'; sortDirection = 'desc'; }
                    }}
                    title="Sort by Count"
                 >
                    # {sortMode === 'count' ? (sortDirection === 'asc' ? '↑' : '↓') : ''}
                 </button>
            </div>
        </div>
        
        <div class="list-content-wrapper">
            <div class="company-list">
                {#if filteredCompanies.length === 0}
                    <div class="empty-list">
                        <p>No companies found.</p>
                    </div>
                {:else}
                    {#each filteredCompanies as company}
                        <!-- Add ID for scroll target if it matches a group starter? 
                             Or just group them? Simple list with IDs on items is easiest for now if we track first of each letter.
                             Let's just put ID on every item that starts a new letter.
                        -->
                        {@const char = company.name.charAt(0).toUpperCase()}
                        {@const isFirst = filteredCompanies.findIndex(c => c.name.charAt(0).toUpperCase() === char) === filteredCompanies.indexOf(company)}
                        
                        <a href="/companies/{company.name}" 
                           class="company-item"
                           class:active={$page.params.name === company.name}
                           id={isFirst && /[A-Z]/.test(char) ? `group-${char}` : (isFirst ? `group-#` : undefined)}
                        >
                            <div class="icon">🏢</div>
                            <div class="info">
                                <span class="name">{company.name}</span>
                                <span class="count">{company.count} contact{company.count !== 1 ? 's' : ''}</span>
                            </div>
                        </a>
                    {/each}
                {/if}
            </div>

            <div class="alpha-sidebar">
                {#each alphaGroups as char}
                    <button class="alpha-link" onclick={() => scrollToLetter(char)}>{char}</button>
                {/each}
             </div>
        </div>
    </div>

    <div class="detail-pane" class:hidden-mobile={!isDetailActive}>
        {#if isDetailActive}
             <div class="mobile-nav">
                 <a href="/companies" class="back-link">← Back to List</a>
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
        width: 320px;
        border-right: 1px solid var(--color-border);
        display: flex;
        flex-direction: column;
        background: var(--color-bg);
        flex-shrink: 0;
    }

    .detail-pane {
        flex: 1;
        overflow-y: auto;
        background: var(--color-bg);
    }
    
    :global([data-theme="dark"]) .detail-pane {
        background: var(--color-bg) !important;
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
    
    .controls-row {
        display: flex;
        gap: 0.5rem;
    }

    .search-input {
        flex: 1;
    }
    
    .list-content-wrapper {
        display: flex;
        flex: 1;
        overflow: hidden;
    }
    
    .alpha-sidebar {
        width: 24px;
        display: flex;
        flex-direction: column;
        align-items: center;
        padding: 0.5rem 0;
        background: var(--color-surface);
        border-right: 1px solid var(--color-border);
        font-size: 0.7rem;
        overflow-y: auto;
        flex-shrink: 0;
    }
    
    .alpha-link {
        background: none;
        border: none;
        color: var(--color-text-muted);
        cursor: pointer;
        padding: 2px;
        margin-bottom: 2px;
        font-weight: 600;
    }
    
    .alpha-link:hover {
        color: var(--color-primary);
    }

    .company-list {
        flex: 1;
        overflow-y: auto;
    }

    .company-item {
        display: flex;
        align-items: center;
        gap: var(--spacing-md);
        padding: var(--spacing-md);
        border-bottom: 1px solid var(--color-border);
        color: var(--color-text-main);
        text-decoration: none;
        transition: background 0.1s;
    }

    .company-item:hover {
        background: #f8fafc;
    }
    
    :global([data-theme="dark"]) .company-item:hover {
        background: #1e293b;
    }

    .company-item.active {
        background: #eff6ff;
        border-left: 3px solid var(--color-primary);
    }

    :global([data-theme="dark"]) .company-item.active {
         background: var(--color-primary-muted, #3730a3);
         border-left: 3px solid var(--color-primary-light, #a5b4fc);
    }

    .icon {
        width: 2rem;
        height: 2rem;
        background: #e0e7ff; /* Consistent with avatars */
        border-radius: var(--radius-md);
        display: flex;
        align-items: center;
        justify-content: center;
        font-size: 1rem;
    }

    .info {
        display: flex;
        flex-direction: column;
    }

    .name {
        font-weight: 500;
    }

    .count {
        font-size: 0.8rem;
        color: var(--color-text-muted);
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
    
    .btn-icon {
        background: var(--color-surface);
        border: 1px solid var(--color-border);
        border-radius: var(--radius-sm);
        cursor: pointer;
        padding: 0.25rem 0.5rem;
        font-size: 0.8rem;
        display: flex;
        align-items: center;
        width: 32px;
        justify-content: center;
    }

    @media (max-width: 768px) {
        .list-pane {
            width: 100%;
        }
        
        .list-pane.hidden-mobile {
            display: none;
        }
        
        .detail-pane.hidden-mobile {
            display: none;
        }
        
        .mobile-nav {
            display: block;
        }
    }
</style>
