# Decision worksheet

*Fill this in during class. For each decision, write your call **before** the poll results appear. My hat: ______*

The setting: 10,000 new product photos a day, 10 categories, and a catalog team that can review 3,000 photos a day.

---

### D0: What do we build first?
Options: a simple baseline first · a CNN right away · buy a ready-made vision API · keep tagging by hand

- My call and why (one line): ____________________________________________
- How we will know it worked (success measure): ______________________________
- **Class decision:** ____________ · Strongest objection: ______________________

---

### D1: How do we keep the test honest?
Options: hold back part of the training photos to compare models, and open the test set once at the end · use the test set to compare models as we go

- My call and why: ____________________________________________
- What goes wrong if we compare models on the test set? ______________________________
- **Class decision:** ____________

---

### D2: Set the bar before we see any results
*Predict first: what share of photos could a good model tag by itself?* ______ %

Options for the measure: share of wrong tags among the photos the model tags by itself · overall accuracy
Options for the error limit: 1% · 2% · 5%

- My call and why: ____________________________________________
- The review team takes 3,000 of 10,000 photos, so the model must tag at least ______ % by itself.
- **Class decision:** ____________

---

### D3: Which model goes forward?
*Predict first: how much better will the CNN be than the plain ANN?* ______ points of accuracy

Options: the CNN · the ANN · logistic regression

- My call and why: ____________________________________________
- Which matters more here: accuracy, or the share of photos tagged within the bar? ______________________________
- **Class decision:** ____________

---

### D4: Where do we set the confidence threshold?
Above the threshold, the model tags the photo. Below it, the photo goes to a person.

- My threshold and why: ____________________________________________
- Photos to humans per day at my threshold: ______ (capacity 3,000)
- **Class decision:** ____________

---

### D5: Accuracy drops on messy seller photos. What now?
*Predict first: on shifted, rotated and darker photos, accuracy drops from about ____ % to ______ %*

Options: retrain with augmented photos · ship as it is · ask sellers to follow photo guidelines · send every photo to a person

- My call and why: ____________________________________________
- Is this a model fix, a product fix, or both? ______________________________
- **Class decision:** ____________

---

### D6: Launch?
Options: launch with the human review queue · fully automatic · pilot on one category first · do not launch

- My call and why: ____________________________________________
- The early warning I would watch after launch: ______________________________
- **Class decision:** ____________

---

## After class

- The one decision I would change, and why: ____________________________________________
- One place in my own product where an image model could help: ____________________________________________
