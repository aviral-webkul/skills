#!/bin/bash
# Snapshot everything about a product EXCEPT the feature under test, so you can diff
# before/after and prove your edits caused no collateral damage.
#
#   ./snapshot.sh 153 before.json
#   ...make your edits through the admin...
#   ./snapshot.sh 153 after.json
#   diff <(python3 -m json.tool before.json) <(python3 -m json.tool after.json) && echo "NO DIFFERENCES"
#
# Adapt the table list for a non-product section.

set -euo pipefail
ID="${1:?usage: snapshot.sh <product-id> <outfile>}"
OUT="${2:?usage: snapshot.sh <product-id> <outfile>}"
ROOT="${BAGISTO_ROOT:-$(pwd)}"

cd "$ROOT"
php artisan tinker --execute='
$id = '"$ID"';
$out = [
  "attribute_values" => DB::table("product_attribute_values")->where("product_id",$id)->orderBy("id")
      ->get(["attribute_id","locale","channel","text_value","boolean_value","integer_value",
             "float_value","datetime_value","date_value","json_value"])->toArray(),
  "inventories"     => DB::table("product_inventories")->where("product_id",$id)->orderBy("id")->get(["inventory_source_id","qty"])->toArray(),
  "inventory_index" => DB::table("product_inventory_indices")->where("product_id",$id)->orderBy("id")->get(["channel_id","qty"])->toArray(),
  "price_index"     => DB::table("product_price_indices")->where("product_id",$id)->orderBy("id")->get(["customer_group_id","min_price","regular_min_price"])->toArray(),
  "categories"      => DB::table("product_categories")->where("product_id",$id)->orderBy("category_id")->pluck("category_id")->toArray(),
  "images"          => DB::table("product_images")->where("product_id",$id)->orderBy("id")->get(["path","position"])->toArray(),
  "channels"        => DB::table("product_channels")->where("product_id",$id)->pluck("channel_id")->toArray(),
  "relations"       => DB::table("product_relations")->where("parent_id",$id)->orderBy("child_id")->pluck("child_id")->toArray(),
  "product_row"     => DB::table("products")->where("id",$id)->first(),
];
file_put_contents("'"$OUT"'", json_encode($out, JSON_PRETTY_PRINT));
echo "snapshot written: '"$OUT"'\n";
' 2>&1 | tail -2
