# From a neuron to a CNN: a primer for product managers

*Hands-on deep learning lab. Keep this open during the 45-minute overview. Two pages.*

## 1. One neuron

A neuron takes some numbers in, multiplies each by a **weight**, adds them up with a **bias**, and passes the total through an **activation** function.

- The weights say how much each input matters. Training means finding good weights.
- The activation adds a bend. Without it, stacking neurons only ever draws straight lines. The common one today is **ReLU**: keep positive numbers, turn negatives into zero.

A single neuron with no hidden layer is the same as logistic regression, which you met in the churn lab.

## 2. Layers, and why depth helps

An **artificial neural network (ANN)** stacks neurons in layers: an input layer, one or more **hidden layers**, and an output layer. Each layer builds on the one before.

- Early layers learn simple patterns; later layers combine them into complex ones.
- More layers and neurons can fit more complex shapes, but also memorise noise more easily.
- For 10 categories, the output layer has 10 neurons. A **softmax** turns their scores into probabilities that add up to 1.

## 3. How a network learns

| Step | What happens | In plain words |
| --- | --- | --- |
| Forward pass | The input flows through the layers to a prediction | "I think this is a sneaker, 70% sure" |
| Loss | A number that measures how wrong the prediction was | High when confident and wrong |
| Backpropagation | Works out how much each weight contributed to the error | Blame is passed backwards, layer by layer |
| Gradient descent | Nudges every weight a little in the direction that lowers the loss | Walk downhill, one small step at a time |
| Epoch | One full pass over the training data | Networks usually need several |

The size of each step is the **learning rate**. Too big and training jumps around; too small and it takes forever. **Adam** is a popular method that adapts the step size by itself.

## 4. Why images break a plain ANN

A plain ANN needs a flat list of numbers, so an image is **flattened**: every pixel becomes one input.

- A tiny 28 x 28 greyscale photo is 784 inputs. A normal 224 x 224 colour photo is **150,528** inputs. Connect that to 1,000 hidden neurons and you have 150 million weights in the first layer alone.
- Flattening throws away which pixels are neighbours, and neighbours are what make an edge or a shape.
- A shirt moved two pixels to the left looks like a completely new pattern to a flattened network.

## 5. What a CNN does instead

A **convolutional neural network (CNN)** looks at small patches instead of the whole image at once.

| Idea | What it does | Why it helps |
| --- | --- | --- |
| Convolution | A small **filter** (for example 3 x 3) slides across the image and lights up where its pattern appears, such as a vertical edge | The same filter is reused everywhere, so far fewer weights, and a shape is found wherever it sits |
| Feature map | The output of one filter: a map of where its pattern was found | Many filters give many maps |
| Pooling | Shrinks each map by keeping the strongest value in each small window | Smaller, faster, and less sensitive to small shifts |
| Stacking | Conv and pooling blocks repeated | Edges, then textures, then parts, then whole objects |
| Dense layers and softmax at the end | Turn the found features into class probabilities | The same output as an ANN |

## 6. Training ideas every PM should know

- **Train, validation and test.** Train on one set, check progress and compare options on a second (validation), and open the third (test) once, at the end. Peek at the test set while building and its number stops meaning anything.
- **Overfitting.** The model memorises the training photos and does worse on new ones. The gap between training and validation scores shows it.
- **Augmentation.** Make new training photos by shifting, rotating or darkening the ones you have, so the model learns that a shifted shirt is still a shirt.
- **Transfer learning.** Start from a model already trained on millions of photos and teach it only your categories. Most real products start here.
- **Compute and latency.** Bigger models cost more to train and to run, and answer more slowly. That is a product cost, not only an engineering one.
- **Confidence is not certainty.** A model saying "95% sure" can still be wrong, especially on photos unlike its training data.

## 7. Glossary

| Term | Meaning |
| --- | --- |
| Neuron | Weighted sum of inputs plus a bias, passed through an activation |
| Weight, bias | The numbers the network learns |
| Activation (ReLU) | The bend that lets networks learn curves; ReLU keeps positives, zeros negatives |
| Hidden layer | Any layer between input and output |
| Softmax | Turns the final scores into probabilities that sum to 1 |
| Loss | How wrong a prediction is, as one number |
| Gradient descent | Adjust weights step by step to lower the loss |
| Backpropagation | The method that works out each weight's share of the error |
| Epoch | One pass over all the training data |
| Learning rate | The size of each step |
| Parameters | All the weights and biases; a rough measure of model size |
| Convolution, filter | A small pattern detector slid across the image |
| Pooling | Shrinking a feature map by keeping the strongest values |
| Augmentation | New training examples made by changing existing ones |
| Transfer learning | Reusing a model trained on another, bigger task |
| Validation set | Data held back to compare options while building |
| Test set | Data opened once, at the end, to report an honest score |
| Confidence | The model's top probability for a photo |
| Coverage | The share of photos the model tags by itself, without a human |
