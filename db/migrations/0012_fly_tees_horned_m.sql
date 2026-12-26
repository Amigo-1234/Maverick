-- New front photos from the owner: neck label and hang tag now carry the official horned M.
update products set front = '/garments/fly-red-front-m.png', front_tight = '/garments/fly-red-front-m-tight.png', back = '/garments/fly-red-back-m.png', updated_at = now() where slug = 'fly-tee-red';
update product_images set url = '/originals/fly/fly-red-front.jpg', alt = 'Thank God I''m Fly Tee in red, front' where url = '/originals/fly/fly-red.jpg';
update products set front = '/garments/fly-white-front-m.png', front_tight = '/garments/fly-white-front-m-tight.png', back = '/garments/fly-white-back-m.png', updated_at = now() where slug = 'fly-tee-white';
update product_images set url = '/originals/fly/fly-white-front.jpg', alt = 'Thank God I''m Fly Tee in white, front' where url = '/originals/fly/fly-white.jpg';
update products set front = '/garments/fly-black-front-m.png', front_tight = '/garments/fly-black-front-m-tight.png', back = '/garments/fly-black-back-m.png', updated_at = now() where slug = 'fly-tee-black';
update product_images set url = '/originals/fly/fly-black-front.jpg', alt = 'Thank God I''m Fly Tee in black, front' where url = '/originals/fly/fly-black.jpg';
