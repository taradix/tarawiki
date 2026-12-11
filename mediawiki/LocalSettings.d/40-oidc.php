<?php
# OpenID Connect sign-in, only for installations that provide a provider. As
# in taralists, logging in goes straight to the provider; local accounts, e.g.
# the admin, log in at Special:UserLogin?local=1.
if ( getenv( 'OIDC_SERVER_URL' ) ) {
  wfLoadExtensions( [ 'PluggableAuth', 'OpenIDConnect' ] );
  $wgPluggableAuth_EnableLocalLogin = true;
  $wgGroupPermissions['*']['autocreateaccount'] = true;
  # Links sign-ins to existing accounts by email, without checking
  # email_verified: only for providers that verify emails.
  $wgOpenIDConnect_MigrateUsersByEmail = filter_var(
    getenv( 'OIDC_MIGRATE_USERS_BY_EMAIL' ), FILTER_VALIDATE_BOOLEAN );
  $wgMessagesDirs['Tarawiki'] = __DIR__ . '/i18n';
  $oidcName = getenv( 'OIDC_NAME' ) ?: 'OpenID Connect';
  $wgPluggableAuth_Config[ $oidcName ] = [
    'plugin' => 'OpenIDConnect',
    'buttonLabelMessage' => new Wikimedia\Message\MessageValue( 'tarawiki-oidc-login', [ $oidcName ] ),
    'data' => [
      'providerURL' => getenv( 'OIDC_SERVER_URL' ),
      'clientID' => getenv( 'OIDC_CLIENT_ID' ),
      'clientsecret' => getenv( 'OIDC_CLIENT_SECRET' ),
      'codeChallengeMethod' => 'S256',
    ],
  ];

  $wgHooks['AuthChangeFormFields'][] = static function ( $requests, $fieldInfo, &$formDescriptor, $action ) {
    if ( $action === 'login' && !RequestContext::getMain()->getRequest()->getCheck( 'local' ) ) {
      $formDescriptor = array_filter( $formDescriptor,
        static fn ( $name ) => str_starts_with( $name, 'pluggableauthlogin' ), ARRAY_FILTER_USE_KEY );
    }
  };
  # Keeps local=1 when the login form submits to itself.
  $wgHooks['AuthPreserveQueryParams'][] = static function ( &$params, $options ) {
    $params['local'] = RequestContext::getMain()->getRequest()->getVal( 'local' );
  };
  # Submits the provider's button, unless the provider just sent back an error.
  $wgHooks['BeforePageDisplay'][] = static function ( $out, $skin ) {
    $request = $out->getRequest();
    if ( $out->getTitle()->isSpecial( 'Userlogin' ) && !$request->wasPosted() &&
      !$request->getCheck( 'local' ) && !$request->getCheck( 'error' ) ) {
      $out->addInlineScript( "document.addEventListener( 'DOMContentLoaded', () => {
        const button = document.getElementById( 'mw-input-pluggableauthlogin0' );
        button?.form.requestSubmit( button );
      } );" );
    }
  };
}
