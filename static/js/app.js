function togglePassword(inputId, btn) {
    const input = document.getElementById(inputId);
    if (input.type === 'password') {
        input.type = 'text';
        btn.textContent = '🙈';   // closed eye
    } else {
        input.type = 'password';
        btn.textContent = '👁';   // open eye
    }
}
document.addEventListener('DOMContentLoaded', function () {
    const pass = document.getElementById('signup-password');
    const confirm = document.getElementById('signup-confirm');
    if (!pass || !confirm) return;

    confirm.addEventListener('input', function () {
        if (confirm.value && pass.value !== confirm.value) {
            confirm.style.border = '2px solid red';
        } else {
            confirm.style.border = '';
        }
    });
});