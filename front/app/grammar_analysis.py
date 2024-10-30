from transformers import RobertaTokenizer, RobertaForSequenceClassification, T5Tokenizer, T5ForConditionalGeneration
import torch
import errant
import spacy


class GrammarReport():
    input_transcript = []
    corrected_transcript = []
    error_frequency = {} 
    occurence_frequency = {} 
    annotations = {} # index: (type, correction,) arg to __init__

    grammar_score = 0 # no of wrong words / total no of words

    # compute report components
    def __init__(self, user_transcript, annotations):

        self.input_transcript = user_transcript
        self.corrected_transcript = []
        self.annotations = annotations

        error_names = {"ADJ:FORM": "Adjective", "ADV": "Adverb", "DET": "Determinant", "CONJ": "Conjunction", "PREP": "Preposition", "VERB:FORM": "Verb Form", "VERB:SVA": "Subject Verb Agreement", "VERB:TENSE": "Verb Tense", "NOUN": "Noun", "PRON": "Pronoun"}        
        occurence_names = {"M": "Missing", "R": "Replaced", "U": "Unnecessary"}
        
        self.error_frequency = dict(zip(error_names.values(), [0]*len(error_names)))
        self.occurence_frequency = dict(zip(occurence_names.values(), [0]*3))

        num_wrong_words = 0
        num_total_words = 0
        
        for i in range(len(user_transcript)):
            num_total_words += len(user_transcript[i].split(" "))

            try:
                occ, err = annotations[i][1].split(":", 1)
            except KeyError: # no mistake
                self.corrected_transcript.append(user_transcript[i])
                continue
            try:
                self.error_frequency[error_names[err]] += 1
            except KeyError: # miscelleanous error
                self.occurence_frequency[occurence_names[occ]] += 1
            finally:
                self.corrected_transcript.append(annotations[i][0])
                num_wrong_words += len(annotations[i][3].split(" "))

        self.grammar_score = round(1 - num_wrong_words/num_total_words, 3) * 10


        # self.annotations = {}
        # for i, value in annotations.items():
        #     #self.annotations[i] = (value[0].c_str, value[0].type)
        #     self.annotations[i] = tuple(value[:2])

        for value in self.annotations.values():
            value.pop(0)
            value.pop(-1)



class GrammarAnalyser():

    # load and initialise models, tokenisers, etc.
    def __init__(self, modelpath = "../analysis_models/"):
        classifier_name = modelpath + "sentence_classifier"
        self.classifier_tokenizer = RobertaTokenizer.from_pretrained('roberta-base')
        self.classifier = RobertaForSequenceClassification.from_pretrained(classifier_name)

        corrector_name = modelpath + "grammar_corrector"
        self.corrector_tokenizer = T5Tokenizer.from_pretrained('t5-base')
        self.corrector = T5ForConditionalGeneration.from_pretrained(corrector_name)

        nlp = spacy.load('en_core_web_sm')
        self.annotator = errant.load('en', nlp)

    def classify_sentence(self, sentence, device, max_len=128):
        inputs = self.classifier_tokenizer(sentence, return_tensors='pt', truncation=True, padding=True, max_length=max_len)
        inputs = {key: value.to(device) for key, value in inputs.items()}
        
        with torch.no_grad():
            outputs = self.classifier(**inputs)
        logits = outputs.logits
        predicted_label = torch.argmax(logits, dim=1).item()
        
        return predicted_label

    def generate_correct_sentence(self, inputs):
        inputs = self.corrector_tokenizer(inputs, return_tensors="pt", padding=True, truncation=True)
        outputs = self.corrector.generate(**inputs, max_length = 50)
        return [self.corrector_tokenizer.decode(output, skip_special_tokens=True) for output in outputs]

    def annotate_pair(self, sentence_pair):
        orig = self.annotator.parse(sentence_pair[0])
        corr = self.annotator.parse(sentence_pair[1])
        
        for e in self.annotator.annotate(orig, corr):
            return [corr, e.type, e.c_str, e.o_str]

    # input: user's voice transcript, as produced by preprocess_video.get_transcript()
    # output: GrammarReport object
    def get_grammar_report(self, user_transcript):
        device = torch.device('cuda') if torch.cuda.is_available() else torch.device('cpu')
        annotations = {}
        
        for i in range(len(user_transcript)):
            is_correct = self.classify_sentence(user_transcript[i], device)
            if not is_correct:
                corrected = self.generate_correct_sentence([user_transcript[i]])
                annotations[i] = self.annotate_pair([user_transcript[i], corrected[0]])
        
        return GrammarReport(user_transcript, annotations)