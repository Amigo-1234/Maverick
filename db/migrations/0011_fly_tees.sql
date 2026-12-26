-- THANK GOD I'M FLY. tee in red, white and black, from the owner's product photos.
-- Price and sizes confirmed by the owner on 26 December 2026. Quantities were not given: 10 per size is an opening figure to correct in
-- Admin > Inventory. low_stock_at is 0 so the shop never shows a "left in stock" count for these.

insert into products (slug, code, name, colour_label, category_id, price, status, featured, is_new, tag, summary, description, details, front, front_tight, back, back_tight, sort)
  values ('fly-tee-red', 'MV-07', 'Thank God I''m Fly Tee', 'Red / White', (select id from categories where handle = 'tees'), 40000, 'published', false, true, 'TEE',
  'THANK GOD I''M FLY. in big pixel lettering across the chest.', 'THANK GOD I''M FLY. stacked across the chest in chunky pixel lettering. The back is left plain. Oversized, boxy cut with dropped shoulders and a woven MAVERICK neck label.',
  array['Red body','White print','Front print, plain back','Oversized, boxy fit']::text[], '/garments/fly-red-front.png', '/garments/fly-red-front-tight.png', '/garments/fly-red-back.png', '/garments/fly-red-back-tight.png', -3);
insert into product_images (product_id, url, alt, sort) values ((select id from products where slug = 'fly-tee-red'), '/originals/fly/fly-red.jpg', 'Thank God I''m Fly Tee in red, front and back', 0);
insert into variants (product_id, size, colour, stock, low_stock_at, sku, sort)
  select p.id, v.size, 'Red / White', 10, 0, 'MV-07-' || v.size, v.n from products p, (values ('S',0),('M',1),('L',2),('XL',3),('XXL',4)) as v(size, n) where p.slug = 'fly-tee-red';
insert into collection_products (collection_id, product_id, sort)
  select c.id, p.id, -3 from collections c, products p where c.handle in ('new','graphic','oversized') and p.slug = 'fly-tee-red';

insert into products (slug, code, name, colour_label, category_id, price, status, featured, is_new, tag, summary, description, details, front, front_tight, back, back_tight, sort)
  values ('fly-tee-white', 'MV-08', 'Thank God I''m Fly Tee', 'White / Black', (select id from categories where handle = 'tees'), 40000, 'published', false, true, 'TEE',
  'THANK GOD I''M FLY. in big pixel lettering across the chest.', 'THANK GOD I''M FLY. stacked across the chest in chunky pixel lettering. The back is left plain. Oversized, boxy cut with dropped shoulders and a woven MAVERICK neck label.',
  array['White body','Black print','Front print, plain back','Oversized, boxy fit']::text[], '/garments/fly-white-front.png', '/garments/fly-white-front-tight.png', '/garments/fly-white-back.png', '/garments/fly-white-back-tight.png', -2);
insert into product_images (product_id, url, alt, sort) values ((select id from products where slug = 'fly-tee-white'), '/originals/fly/fly-white.jpg', 'Thank God I''m Fly Tee in white, front and back', 0);
insert into variants (product_id, size, colour, stock, low_stock_at, sku, sort)
  select p.id, v.size, 'White / Black', 10, 0, 'MV-08-' || v.size, v.n from products p, (values ('S',0),('M',1),('L',2),('XL',3),('XXL',4)) as v(size, n) where p.slug = 'fly-tee-white';
insert into collection_products (collection_id, product_id, sort)
  select c.id, p.id, -2 from collections c, products p where c.handle in ('new','graphic','oversized') and p.slug = 'fly-tee-white';

insert into products (slug, code, name, colour_label, category_id, price, status, featured, is_new, tag, summary, description, details, front, front_tight, back, back_tight, sort)
  values ('fly-tee-black', 'MV-09', 'Thank God I''m Fly Tee', 'Black / White', (select id from categories where handle = 'tees'), 40000, 'published', false, true, 'TEE',
  'THANK GOD I''M FLY. in big pixel lettering across the chest.', 'THANK GOD I''M FLY. stacked across the chest in chunky pixel lettering. The back is left plain. Oversized, boxy cut with dropped shoulders and a woven MAVERICK neck label.',
  array['Black body','White print','Front print, plain back','Oversized, boxy fit']::text[], '/garments/fly-black-front.png', '/garments/fly-black-front-tight.png', '/garments/fly-black-back.png', '/garments/fly-black-back-tight.png', -1);
insert into product_images (product_id, url, alt, sort) values ((select id from products where slug = 'fly-tee-black'), '/originals/fly/fly-black.jpg', 'Thank God I''m Fly Tee in black, front and back', 0);
insert into variants (product_id, size, colour, stock, low_stock_at, sku, sort)
  select p.id, v.size, 'Black / White', 10, 0, 'MV-09-' || v.size, v.n from products p, (values ('S',0),('M',1),('L',2),('XL',3),('XXL',4)) as v(size, n) where p.slug = 'fly-tee-black';
insert into collection_products (collection_id, product_id, sort)
  select c.id, p.id, -1 from collections c, products p where c.handle in ('new','graphic','oversized') and p.slug = 'fly-tee-black';

insert into inventory_adjustments (variant_id, product_name, size, colour, delta, stock_after, reason, note)
  select v.id, p.name, v.size, v.colour, v.stock, v.stock, 'created', 'Opening stock (quantity to be confirmed)' from variants v join products p on p.id = v.product_id where p.slug like 'fly-tee-%';
