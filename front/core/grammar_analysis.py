from transformers import RobertaTokenizer, RobertaForSequenceClassification, T5Tokenizer, T5ForConditionalGeneration
import torch
import errant
import spacy
import copy

class GrammarReport():
    error_names = {"ADJ:FORM": "Adjective", "ADV": "Adverb", "DET": "Determinant", "CONJ": "Conjunction", "PREP": "Preposition", "VERB:FORM": "Verb Form", "VERB:SVA": "Subject Verb Agreement", "VERB:TENSE": "Verb Tense", "NOUN": "Noun", "PRON": "Pronoun"}        
    occurence_names = {"M": "Missing", "R": "Replaced", "U": "Unnecessary"}

    def __init__(self, user_transcript):
        self.user_transcript = user_transcript
        self.corrected_transcript = copy.deepcopy(user_transcript)
        self.score = 0
        self.error_frequency = dict(zip(GrammarReport.error_names.values(), [0]*10))
        self.error_frequency['Miscellaneous'] = 0
        self.occurence_frequency = dict(zip(GrammarReport.occurence_names.values(), [0]*3))
        self.num_total_words = 0
        self.num_incorrect_words = 0

    def update_metrics(self, i, correct_sentence, annotations):
        self.corrected_transcript[i] = correct_sentence
        
        for annot in annotations:
            print(annot.__dict__)
            occ, err = annot.type.split(":", 1)
            try:
                self.error_frequency[GrammarReport.error_names[err]] += 1
            except KeyError: # miscellaneous error
                self.error_frequency['Miscellaneous'] += 1
            finally:
                self.occurence_frequency[GrammarReport.occurence_names[occ]] += 1
                self.num_incorrect_words += len(annot.o_str.split(" "))

    def calculate_score(self):
        try:
            self.score = round((1 - self.num_incorrect_words/self.num_total_words) * 10, 2)
        except ZeroDivisionError:
            print("Invalid transcript: does not have sufficient words.")




class GrammarAnalyser():

    def __init__(self, modelpath = "analysis_models/"):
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
        return self.annotator.annotate(orig, corr)
        

    def get_grammar_report(self, user_transcript):
        device = torch.device('cuda') if torch.cuda.is_available() else torch.device('cpu')
        report = GrammarReport(user_transcript)
        
        for i in range(len(user_transcript)):
            user_transcript[i] = user_transcript[i].strip()
            report.num_total_words += len(user_transcript[i].split(" "))

            is_correct = self.classify_sentence(user_transcript[i], device)
            if not is_correct:
                corrected = self.generate_correct_sentence([user_transcript[i]])[0].strip()
                if corrected != user_transcript[i]:
                    res = self.annotate_pair([user_transcript[i].strip(), corrected])
                    if res:
                        report.update_metrics(i, corrected, res)
            
        report.calculate_score()
        return report
