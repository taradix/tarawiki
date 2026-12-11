<?php
# OpenID Connect sign-in, only for installations that provide a provider. The
# local login stays, e.g. for the admin.
if ( getenv( 'OIDC_SERVER_URL' ) ) {
  wfLoadExtensions( [ 'PluggableAuth', 'OpenIDConnect' ] );
  $wgPluggableAuth_EnableLocalLogin = true;
  $wgGroupPermissions['*']['autocreateaccount'] = true;
  # Links sign-ins to existing accounts by email, without checking
  # email_verified: only for providers that verify emails.
  $wgOpenIDConnect_MigrateUsersByEmail = filter_var(
    getenv( 'OIDC_MIGRATE_USERS_BY_EMAIL' ), FILTER_VALIDATE_BOOLEAN );
  $wgPluggableAuth_Config[ getenv( 'OIDC_NAME' ) ?: 'OpenID Connect' ] = [
    'plugin' => 'OpenIDConnect',
    'data' => [
      'providerURL' => getenv( 'OIDC_SERVER_URL' ),
      'clientID' => getenv( 'OIDC_CLIENT_ID' ),
      'clientsecret' => getenv( 'OIDC_CLIENT_SECRET' ),
      'codeChallengeMethod' => 'S256',
    ],
  ];
}
