<?php
/**
 * Plugin Name: OficioOS Connect
 * Description: Conecta tu sitio web de WordPress con tu cuenta de OficioOS para recibir solicitudes de clientes y gestionarlas con pagos CoDi.
 * Version: 1.0.0
 * Author: Oscar Ballen
 * Author URI: https://oficioos.onrender.com
 */

if ( ! defined( 'ABSPATH' ) ) {
    exit;
}

function oficioos_job_form_shortcode() {
    ob_start();
    ?>
    <form action="<?php echo esc_url( admin_url('admin-post.php') ); ?>" method="POST" class="oficioos-form" style="background: #f8f9fa; padding: 20px; border-radius: 10px; box-shadow: 0 4px 6px rgba(0,0,0,0.1);">
        <h3 style="margin-bottom: 20px; font-weight: bold;">Solicitar un Servicio</h3>
        <input type="hidden" name="action" value="oficioos_submit_job">
        <?php wp_nonce_field( 'oficioos_job_nonce' ); ?>
        
        <p>
            <label style="font-weight: bold;">Título del problema (Ej. Fuga de agua):</label><br>
            <input type="text" name="job_title" required style="width: 100%; padding: 10px; margin-top: 5px; border: 1px solid #ccc; border-radius: 5px;">
        </p>
        <p>
            <label style="font-weight: bold;">Descripción del problema:</label><br>
            <textarea name="job_description" rows="4" required style="width: 100%; padding: 10px; margin-top: 5px; border: 1px solid #ccc; border-radius: 5px;"></textarea>
        </p>
        <p>
            <label style="font-weight: bold;">Presupuesto aproximado ($ MXN):</label><br>
            <input type="number" name="job_budget" required style="width: 100%; padding: 10px; margin-top: 5px; border: 1px solid #ccc; border-radius: 5px;">
        </p>
        <p>
            <button type="submit" style="background: #0d6efd; color: white; padding: 12px 20px; border: none; border-radius: 5px; font-weight: bold; cursor: pointer; width: 100%;">
                Enviar Solicitud a OficioOS
            </button>
        </p>
    </form>
    <?php
    return ob_get_clean();
}
add_shortcode( 'oficioos_form', 'oficioos_job_form_shortcode' );

function oficioos_handle_form_submission() {
    if ( ! isset( $_POST['oficioos_job_nonce'] ) || ! wp_verify_nonce( $_POST['oficioos_job_nonce'], 'oficioos_job_nonce' ) ) {
        wp_die('Error de seguridad. Intenta de nuevo.');
    }

    $title = sanitize_text_field( $_POST['job_title'] );
    $description = sanitize_textarea_field( $_POST['job_description'] );
    $budget = floatval( $_POST['job_budget'] );

    $api_url = 'https://oficioos.onrender.com/api/v1/wordpress/jobs/';

    $body = array(
        'title' => $title,
        'description' => $description,
        'budget' => $budget,
        'location' => 'CDMX'
    );

    $response = wp_remote_post( $api_url, array(
        'method'    => 'POST',
        'timeout'   => 45,
        'headers'   => array(
            'Content-Type' => 'application/json',
            'X-OficioOS-Key' => 'oficioos_secret_key_2026'
        ),
        'body'      => json_encode( $body ),
    ) );

    if ( is_wp_error( $response ) ) {
        wp_die('Error al conectar con OficioOS. Por favor, intenta más tarde.');
    }

    wp_redirect( home_url( '/gracias-oficioos/' ) );
    exit;
}
add_action( 'admin_post_oficioos_submit_job', 'oficioos_handle_form_submission' );
add_action( 'admin_post_nopriv_oficioos_submit_job', 'oficioos_handle_form_submission' );