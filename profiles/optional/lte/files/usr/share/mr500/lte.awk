# SPDX-License-Identifier: GPL-2.0-only
# FG621-EA field positions documented by thezedt. Never export cell or SIM IDs.
BEGIN { FS = ","; ca = "unknown"; rsrp = rsrq = sinr = band = secondary = "-" }
{ gsub(/[[:space:]]/, "") }
/^1,4,/ && NF >= 14 && $9 ~ /^[0-9]+$/ && $9 > 0 && $9 <= 88 {
    band = $9 + 0
    if ($13 ~ /^[0-9]+$/ && $13 >= 1 && $13 <= 97) rsrp = $13 - 141
    if ($14 ~ /^[0-9]+$/ && $14 <= 34) rsrq = ($14 - 34) / 2 - 3
    if ($11 ~ /^-?[0-9]+$/ && $11 >= -100 && $11 <= 100) sinr = $11 / 2
}
/^PCC:[0-9]+,/ && ca == "unknown" { ca = "4G" }
/^SCC[0-9]+:2,/ && $3 ~ /^[0-9]+$/ && $3 > 100 && $3 <= 188 {
    ca = "4G+"
    secondary = $3 - 100
}
END {
    if (band == "-") exit 1
    print ca, band, secondary, rsrp, rsrq, sinr
}
