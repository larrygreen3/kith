<script>
    import { onMount } from "svelte";
    import { goto } from "$app/navigation";
    import { token } from "$lib/stores/auth";
    import { get } from "svelte/store";

    onMount(() => {
        if (get(token)) {
            goto("/home");
        } else {
            goto("/login");
        }
    });
</script>
