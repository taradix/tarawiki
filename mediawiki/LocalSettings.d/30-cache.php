<?php
# Without these, MediaWiki keeps its localisation and object caches in the
# database and reads them back on every request, even the monitoring probes.
$wgCacheDirectory = "$IP/cache";
$wgMainCacheType = CACHE_ACCEL;
