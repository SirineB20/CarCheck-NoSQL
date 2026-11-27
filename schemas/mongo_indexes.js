use('carcheck');
db.cars.createIndex({car_id:1},{unique:true});
db.cars.createIndex({owner_id:1});
db.technical_visits.createIndex({visit_id:1},{unique:true});
db.technical_visits.createIndex({car_id:1,visit_date:-1});
db.technical_visits.createIndex({result:1,visit_date:-1});
db.defects.createIndex({car_id:1,category:1,severity:1});
db.repairs.createIndex({defect_id:1});
db.appointments.createIndex({owner_id:1,appointment_date:1});

// Collections liées aux photos de démonstration
db.car_images.createIndex({image_id:1},{unique:true});
db.car_images.createIndex({car_id:1, image_type:1});
db.car_images.createIndex({visit_id:1});
db.visual_findings.createIndex({finding_id:1},{unique:true});
db.visual_findings.createIndex({car_id:1, visit_id:1});
