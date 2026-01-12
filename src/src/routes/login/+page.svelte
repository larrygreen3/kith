<script lang="ts">
    import { api } from "$lib/api";
    import { token } from "$lib/stores/auth";
    import { goto } from "$app/navigation";

    let email = "";
    let password = "";
    let error = "";

    async function login() {
        try {
            // Need form-data for OAuth2PasswordRequestForm
            const formData = new FormData();
            formData.append("username", email);
            formData.append("password", password);

            const res = await fetch("http://localhost:8000/token", {
                method: "POST",
                body: formData,
            });

            if (!res.ok) {
                throw new Error("Login failed");
            }
            const data = await res.json();
            token.set(data.access_token);
            goto("/home");
        } catch (e: any) {
            error = e.message;
        }
    }

    async function register() {
        try {
            await api("POST", "/users/", { email, password });
            await login();
        } catch (e: any) {
            error = e.message;
        }
    }
</script>

<div class="auth-page">
    <div class="auth-card card">
        <div class="brand">
            <div class="logo">K</div>
            <span>Kith</span>
        </div>

        <h2>Welcome Back</h2>

        {#if error}
            <div class="error-alert">{error}</div>
        {/if}

        <form
            onsubmit={(e) => {
                e.preventDefault();
                login();
            }}
            class="login-form"
        >
            <div class="form-group">
                <label for="email">Email</label>
                <input
                    id="email"
                    type="email"
                    bind:value={email}
                    placeholder="you@example.com"
                    class="input"
                    autocomplete="email"
                />
            </div>

            <div class="form-group">
                <label for="password">Password</label>
                <input
                    id="password"
                    type="password"
                    bind:value={password}
                    placeholder="••••••••"
                    class="input"
                    autocomplete="current-password"
                />
            </div>

            <button type="submit" class="btn">Sign In</button>
        </form>

        <div class="actions">
            <!-- Sign In moved to form -->
            <button onclick={register} class="btn secondary"
                >Create Account</button
            >
        </div>
    </div>
</div>

<style>
    .auth-page {
        display: flex;
        align-items: center;
        justify-content: center;
        min-height: 100vh;
        background: var(--color-bg);
    }

    .auth-card {
        width: 100%;
        max-width: 400px;
        display: flex;
        flex-direction: column;
        gap: var(--spacing-md);
    }

    .brand {
        display: flex;
        align-items: center;
        justify-content: center;
        gap: var(--spacing-sm);
        margin-bottom: var(--spacing-sm);
        font-weight: 700;
        font-size: 1.5rem;
        color: var(--color-primary);
    }

    .logo {
        width: 40px;
        height: 40px;
        background: var(--color-primary);
        color: white;
        border-radius: var(--radius-md);
        display: flex;
        align-items: center;
        justify-content: center;
        font-size: 1.5rem;
    }

    h2 {
        text-align: center;
        color: var(--color-text-main);
        margin-bottom: var(--spacing-sm);
        font-size: 1.25rem;
    }

    .form-group {
        display: flex;
        flex-direction: column;
        gap: var(--spacing-xs);
    }

    label {
        font-size: 0.875rem;
        font-weight: 500;
        color: var(--color-text-muted);
    }

    .actions {
        display: flex;
        flex-direction: column;
        gap: var(--spacing-md);
        margin-top: var(--spacing-sm);
    }

    .error-alert {
        background: #fef2f2;
        color: var(--color-danger);
        padding: var(--spacing-sm);
        border-radius: var(--radius-sm);
        font-size: 0.875rem;
        border: 1px solid #fecaca;
    }
</style>
