<?php
# Sign-in through taramid's Keycloak, keeping the local login for the admin.
wfLoadExtensions( [ 'PluggableAuth', 'OpenIDConnect' ] );
$wgPluggableAuth_EnableLocalLogin = true;
$wgGroupPermissions['*']['autocreateaccount'] = true;
# Keycloak verifies emails, so its users may claim the accounts that predate it.
$wgOpenIDConnect_MigrateUsersByEmail = true;
$wgPluggableAuth_Config['Taram'] = [
  'plugin' => 'OpenIDConnect',
  'data' => [
    'providerURL' => getenv( 'OIDC_ISSUER' ),
    'clientID' => 'wiki',
    'clientsecret' => trim( file_get_contents( '/run/secrets/wiki_client_secret' ) ),
    'codeChallengeMethod' => 'S256',
  ],
];
