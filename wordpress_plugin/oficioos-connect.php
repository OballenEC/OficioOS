<?php
/**
 * Plugin Name: OficioOS Connect
 * Description: Conecta tu sitio web de WordPress con tu cuenta de OficioOS.
 * Version: 2.0.0
 * Author: Oscar Ballen
 */

if ( ! defined( 'ABSPATH' ) ) { exit; }

// 1. Formulario con estilos nativos de WordPress
function oficioos_job_form_shortcode() {
    ob_start();
    ?>
    <div class="oficioos-form-container" style="max-width: 600px; margin: 0 auto;">
        <h3 style="margin-bottom: 20px; font-weight: bold; color: #333;">Solicitar un Servicio</h3>
        <form action="<?php echo esc_url( admin_url('admin-post.php') ); ?>" method="POST">
            <input type="hidden" name="action" value="oficioos_submit_job">
            <?php wp_nonce_field( 'oficioos_job_nonce' ); ?>
            
            <p class="form-group">
                <label for="job_title" style="display:block; margin-bottom: 5px; font-weight: 600;">TÃ­tulo del problema:</label>
                <input type="text" id="job_title" name="job_title" class="regular-text" required style="width:100%; padding: 10px; border: 1px solid #ddd; border-radius: 4px;">
            </p>
            <p class="form-group">
                <label for="job_description" style="display:block; margin-bottom: 5px; font-weight: 600;">DescripciÃ³n del problema:</label>
                <textarea id="job_description" name="job_description" rows="4" required style="width:100%; padding: 10px; border: 1px solid #ddd; border-radius: 4px;"></textarea>
            </p>
            <p class="form-group">
                <label for="job_budget" style="display:block; margin-bottom: 5px; font-weight: 600;">Presupuesto aproximado ($ MXN):</label>
                <input type="number" id="job_budget" name="job_budget" required style="width:100%; padding: 10px; border: 1px solid #ddd; border-radius: 4px;">
            </p>
            <p>
                <button type="submit" class="button button-primary" style="background-color: #0d6efd; color: white; padding: 12px 20px; border: none; border-radius: 4px; font-weight: bold; cursor: pointer; width: 100%; font-size: 16px;">
                    Enviar Solicitud a OficioOS
                </button>
            </p>
        </form>
    </div>
    <?php
    return ob_get_clean();
}
add_shortcode( 'oficioos_form', 'oficioos_job_form_shortcode' );

// 2. Mostrar el estado del profesional (Nuevo Shortcode)
function oficioos_status_shortcode() {
    ob_start();
    ?>
    <div class="oficioos-status-container" style="background: #f8f9fa; padding: 20px; border-radius: 8px; border-left: 4px solid #0d6efd;">
        <h4 style="margin-top:0; color: #0d6efd;">ðŸ“Š Tus EstadÃ­sticas en OficioOS</h4>
        <p>Conectado como profesional verificado.</p>
        <a href="https://oficioos.onrender.com/dashboard/" target="_blank" style="display: inline-block; background: #0d6efd; color: white; padding: 8px 16px; text-decoration: none; border-radius: 4px;">Ir a mi Panel Pro</a>
    </div>
    <?php
    return ob_get_clean();
}
add_shortcode( 'oficioos_status', 'oficioos_status_shortcode' );

// 3. Manejar el envÃ­o (Mantenemos la lÃ³gica robusta)
function oficioos_handle_form_submission() {
    if ( ! isset( $_POST['oficioos_job_nonce'] ) || ! wp_verify_nonce( $_POST['oficioos_job_nonce'], 'oficioos_job_nonce' ) ) {
        wp_die('Error de seguridad.');
    }

    $api_url = 'https://oficioos.onrender.com/api/v1/wordpress/jobs/';
    $body = array(
        'title' => sanitize_text_field( $_POST['job_title'] ),
        'description' => sanitize_textarea_field( $_POST['job_description'] ),
        'budget' => floatval( $_POST['job_budget'] ),
        'location' => 'CDMX'
    );

    $response = wp_remote_post( $api_url, array(
        'method'    => 'POST',
        'timeout'   => 45,
        'headers'   => array('Content-Type' => 'application/json', 'X-OficioOS-Key' => 'oficioos_secret_key_2026',
            'X-Idempotency-Key' => wp_generate_uuid4()),
        'body'      => json_encode( $body ),
    ) );

    if ( is_wp_error( $response ) ) {
        wp_die('Error al conectar con OficioOS.');
    }
    wp_redirect( home_url( '/gracias/' ) );
    exit;
}
add_action( 'admin_post_oficioos_submit_job', 'oficioos_handle_form_submission' );
add_action( 'admin_post_nopriv_oficioos_submit_job', 'oficioos_handle_form_submission' );