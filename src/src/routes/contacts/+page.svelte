<script lang="ts">
    // Empty state logic
</script>

<div class="empty-state">
    <div class="content">
        <span class="icon">👥</span>
        <h2>Select a Contact</h2>
        <p>Choose a contact from the list to view details or add a new one.</p>
    </div>
</div>

<style>
    .empty-state {
        height: 100%;
        display: flex;
        align-items: center;
        justify-content: center;
        color: var(--color-text-muted);
        background: var(--color-bg);
    }

    .content {
        text-align: center;
    }

    .icon {
        font-size: 3rem;
        margin-bottom: var(--spacing-md);
        display: block;
        opacity: 0.5;
    }

    h2 {
        font-size: 1.5rem;
        margin-bottom: var(--spacing-sm);
        color: var(--color-text-main);
    }
</style>
