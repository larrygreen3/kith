<script lang="ts">
    import "../app.css";
    import { page } from "$app/stores";
    import { token } from "$lib/stores/auth";
    import { theme } from "$lib/stores/theme";
    import { goto } from "$app/navigation";
    import { get } from "svelte/store";
    import CommandPalette from "$lib/components/CommandPalette.svelte";
    import { fade } from "svelte/transition";
    import { browser } from "$app/environment";

    import { onMount, onDestroy } from "svelte";
    
    let { children } = $props();

    function logout() {
        token.set(null);
        goto("/login");
    }

    // Determine if we should show the sidebar (hide on login)
    let showSidebar = $derived($page.url.pathname !== "/login");

    // State for mobile sidebar
    let isMobileMenuOpen = $state(false);
    
    let sidebarWidth = $state(240);
    let isResizing = $state(false);
    let isCollapsed = $state(false);

    function toggleMobileMenu() {
        isMobileMenuOpen = !isMobileMenuOpen;
    }

    function closeMobileMenu() {
        isMobileMenuOpen = false;
    }
    
    function toggleCollapse() {
        isCollapsed = !isCollapsed;
        if (browser) localStorage.setItem('sidebarCollapsed', String(isCollapsed));
    }

    $effect(() => {
        // Simple auth guard: if no token and not on login page, redirect
        const t = get(token);
        if (!t && $page.url.pathname !== "/login") {
            goto("/login");
        }
        
        // Close menu on navigation
        if (browser) {
             const path = $page.url.pathname;
             closeMobileMenu();
        }
    });

    onMount(() => {
        if (browser) {
            const savedWidth = localStorage.getItem('sidebarWidth');
            if (savedWidth) sidebarWidth = parseInt(savedWidth);
            
            const savedCollapsed = localStorage.getItem('sidebarCollapsed');
            if (savedCollapsed) isCollapsed = savedCollapsed === 'true';
        }
    });

    function startResize(e: MouseEvent) {
        if (window.innerWidth <= 768) return; // No resize on mobile
        if (isCollapsed) return; // No resize when collapsed
        isResizing = true;
        window.addEventListener('mousemove', handleMouseMove);
        window.addEventListener('mouseup', stopResize);
        document.body.style.cursor = 'col-resize'; // Global cursor
        document.body.style.userSelect = 'none'; // Prevent selection
    }

    function handleMouseMove(e: MouseEvent) {
        if (isResizing) {
            const newWidth = Math.max(200, Math.min(400, e.clientX));
            sidebarWidth = newWidth;
            if (browser) localStorage.setItem('sidebarWidth', String(newWidth));
        }
    }

    function stopResize() {
        isResizing = false;
        window.removeEventListener('mousemove', handleMouseMove);
        window.removeEventListener('mouseup', stopResize);
        document.body.style.cursor = '';
        document.body.style.userSelect = '';
    }
    
    onDestroy(() => {
        if (typeof window !== 'undefined') {
            window.removeEventListener('mousemove', handleMouseMove);
            window.removeEventListener('mouseup', stopResize);
        }
    });
</script>

<div class="app-shell">
    <!-- Mobile Header -->
    <header class="mobile-header">
        <button onclick={toggleMobileMenu} class="btn-icon">
            ☰
        </button>
        <span class="mobile-brand">Kith</span>
    </header>

    {#if showSidebar}
        <aside class="sidebar" 
               class:mobile-open={isMobileMenuOpen}
               class:collapsed={isCollapsed}
               style="width: {isMobileMenuOpen ? 'auto' : (isCollapsed ? '56px' : sidebarWidth + 'px')}">
            <div class="sidebar-header">
                {#if !isCollapsed}
                    <div class="brand">
                        <div class="logo">K</div>
                        <span>Kith</span>
                    </div>
                {:else}
                    <div class="logo centered">K</div>
                {/if}
                
                <!-- Close button for mobile -->
                <button onclick={closeMobileMenu} class="btn-icon mobile-close">
                    ×
                </button>
            </div>
            
            <nav>
                <a href="/home" class:active={$page.url.pathname === "/home"} title="Home">
                    <span class="icon">🏠</span> 
                    {#if !isCollapsed}<span>Home</span>{/if}
                </a>
                <a href="/contacts" class:active={$page.url.pathname.startsWith("/contacts")} title="Contacts">
                    <span class="icon">👥</span>
                    {#if !isCollapsed}<span>Contacts</span>{/if}
                </a>
                <a href="/companies" class:active={$page.url.pathname.startsWith("/companies")} title="Companies">
                    <span class="icon">🏢</span>
                    {#if !isCollapsed}<span>Companies</span>{/if}
                </a>
                <a href="/network" class:active={$page.url.pathname === "/network"} title="Network">
                    <span class="icon">🕸️</span>
                    {#if !isCollapsed}<span>Network</span>{/if}
                </a>
            </nav>
            
            <!-- Collapse Toggle (Desktop only) -->
            <button class="collapse-toggle" onclick={toggleCollapse} aria-label={isCollapsed ? "Expand Sidebar" : "Collapse Sidebar"}>
                {isCollapsed ? '»' : '«'}
            </button>

            <div class="footer">
                <button onclick={() => theme.update(t => t === 'light' ? 'dark' : 'light')} class="btn-icon theme-toggle" title="Toggle Theme">
                    {$theme === 'light' ? '🌙' : '☀️'}
                </button>
                {#if !isCollapsed}
                    <div class="spacer"></div>
                    <button onclick={logout} class="btn-link">Logout</button>
                {/if}
            </div>
        </aside>
        
        <!-- Sidebar Resizer (Desktop Only) -->
        {#if !isCollapsed}
            <div class="sidebar-resizer" onmousedown={startResize}></div>
        {/if}
        
        <!-- Mobile Overlay -->
        {#if isMobileMenuOpen}
            <div 
                class="mobile-overlay" 
                onclick={closeMobileMenu}
                onkeydown={(e) => e.key === 'Escape' && closeMobileMenu()}
                role="button"
                tabindex="0"
                aria-label="Close menu"
            ></div>
        {/if}
    {/if}

    <main class="main-content">
        {#key $page.url.pathname}
            <div in:fade={{ duration: 150, delay: 150 }} out:fade={{ duration: 150 }} class="page-transition">
                {@render children()}
            </div>
        {/key}
    </main>
</div>

<CommandPalette />

<style>
    .app-shell {
        display: flex;
        min-height: 100vh;
        flex-direction: column; /* Mobile first: column (header + content) */
    }

    /* Desktop: Row layout */
    @media (min-width: 769px) {
        .app-shell {
            flex-direction: row;
        }
    }

    .mobile-header {
        display: flex;
        align-items: center;
        padding: var(--spacing-md);
        background: var(--color-surface);
        border-bottom: 1px solid var(--color-border);
        gap: var(--spacing-md);
    }
    
    .mobile-brand {
        font-weight: 700;
        font-size: 1.25rem;
        color: var(--color-primary);
    }

    .sidebar {
        /* width set via style */
        background: var(--color-surface);
        border-right: 1px solid var(--color-border);
        display: flex;
        flex-direction: column;
        padding: var(--spacing-lg);
        height: 100vh;
        z-index: 50;
        flex-shrink: 0;
        transition: width 0.2s;
        position: relative;
    }
    
    .sidebar.collapsed {
        padding: var(--spacing-sm) 0;
        align-items: center;
    }
    
    .sidebar.collapsed nav a {
        justify-content: center;
        padding: var(--spacing-sm);
    }
    
    .collapse-toggle {
        background: var(--color-surface);
        border: 1px solid var(--color-border);
        border-radius: 50%;
        width: 24px;
        height: 24px;
        display: flex; /* Always visible on desktop */
        align-items: center;
        justify-content: center;
        position: absolute;
        right: -12px;
        top: 20px;
        cursor: pointer;
        z-index: 52;
        font-size: 1rem;
        color: var(--color-text-muted);
        box-shadow: var(--shadow-sm);
        transition: all 0.2s;
    }

    .collapse-toggle:hover {
        color: var(--color-primary);
        border-color: var(--color-primary);
        transform: scale(1.1);
    }
    
    /* Removed .sidebar:hover .collapse-toggle block as it is now always flex */
    
    .sidebar-resizer {
        width: 5px;
        cursor: col-resize;
        background: transparent;
        z-index: 51;
        margin-left: -3px; /* Center on border */
        height: 100vh;
        position: sticky;
        top: 0;
        display: none; /* Mobile hidden */
    }
    
    .sidebar-resizer:hover, .sidebar-resizer:active {
        background: var(--color-primary);
        opacity: 0.5;
    }
    
    @media (min-width: 769px) {
        .sidebar-resizer {
            display: block;
        }
        
        .sidebar:hover .collapse-toggle {
            display: flex;
        }

        .mobile-header {
            display: none;
        }

        .mobile-close {
            display: none;
        }
    }
    
    @media (max-width: 768px) {
        .collapse-toggle {
            display: none !important;
        }
    }

    .sidebar-header {
        display: flex;
        justify-content: space-between;
        align-items: center;
        margin-bottom: var(--spacing-xl);
        width: 100%;
    }

    .brand {
        display: flex;
        align-items: center;
        gap: var(--spacing-sm);
        /* margin-bottom handled by sidebar-header */
        font-weight: 700;
        font-size: 1.25rem;
        color: var(--color-primary);
        white-space: nowrap;
        overflow: hidden;
    }

    .logo {
        width: 32px;
        height: 32px;
        background: var(--color-primary);
        color: white;
        border-radius: var(--radius-md);
        display: flex;
        align-items: center;
        justify-content: center;
        font-size: 1.2rem;
        flex-shrink: 0; /* Prevent shrinking */
    }
    
    .logo.centered {
        margin: 0 auto;
    }

    nav {
        display: flex;
        flex-direction: column;
        gap: var(--spacing-xs);
        flex: 1;
        width: 100%;
        overflow-x: hidden; /* Prevent horizontal scroll during transition */
    }

    nav a {
        display: flex;
        align-items: center;
        gap: var(--spacing-md);
        padding: var(--spacing-sm) var(--spacing-md);
        border-radius: var(--radius-md);
        color: var(--color-text-muted);
        font-weight: 500;
        overflow: hidden;
    }

    nav a:hover {
        background: var(--color-bg);
        color: var(--color-text-main);
        text-decoration: none;
    }

    nav a.active {
        background: #eff6ff;
        color: var(--color-primary);
    }

    .icon {
        font-size: 1.2rem;
        flex-shrink: 0;
    }

    .footer {
        border-top: 1px solid var(--color-border);
        padding-top: var(--spacing-md);
        display: flex;
        align-items: center;
        gap: var(--spacing-sm);
        width: 100%;
        justify-content: center; /* Center content when collapsed */
    }
    
    .spacer {
        flex: 1;
    }
    
    .theme-toggle {
        font-size: 1rem;
        padding: 0.25rem;
        border-radius: var(--radius-sm);
    }
    
    .theme-toggle:hover {
        background: var(--color-bg);
    }

    .btn-link {
        background: none;
        border: none;
        color: var(--color-text-muted);
        cursor: pointer;
        padding: 0;
        font-size: 0.9rem;
    }
    
    .btn-link:hover {
        color: var(--color-danger);
    }
    
    .btn-icon {
        background: none;
        border: none;
        font-size: 1.25rem;
        cursor: pointer;
        padding: 0.25rem;
    }

    .main-content {
        flex: 1;
        background: var(--color-bg);
        overflow-y: auto;
        min-width: 0; 
    }

    .page-transition {
        height: 100%;
        display: flex;
        flex-direction: column;
    }
    
    .mobile-overlay {
        position: fixed;
        inset: 0;
        background: rgba(0,0,0,0.5);
        z-index: 40;
    }
</style>
