<!-- page 1 -->
<div style="text-align: center;"><img src="main.paddleocr-img/p1_img_in_image_box_26_871_179_1170.jpg" alt="Image" width="12%" /></div>


PHILHEALTH CIRCULAR

No. 1024 - 8006

TO

: ACCREDITED HEALTH FACILITIES, MEDICAL SOCIETIES, PHILHEALTH REGIONAL OFFICES, BRANCHES, LOCAL HEALTH INSURANCE OFFICES, AND ALL OTHERS CONCERNED



SUBJECT : Implementation of Shadow Billing for the Transition to Diagnosis-Related Groups (DRG) (Revision 1)

### I. RATIONALE

PhilHealth currently implements the All Case Rates (ACR) system (PhilHealth Circular No. 31 s. 2013) which is a case-based payment mechanism where accredited health facilities (HF) file individual claims per inpatient episode of care. In this current payment system, HFs are only allowed to file claims for a maximum of two diagnosis and/or procedure codes for reimbursement for the entire episode of care for a patient, thus limiting PhilHealth coverage. Further, ACR implementation has remained unchanged since 2014.

The Universal Health Care (UHC) Act aims to improve its coverage for inpatient services by shifting PhilHealth from the ACR provider payment mechanism to Philippine Diagnosis-Related Groups (PHL-DRGs) in accordance with PhilHealth Board Resolution (PBR) No. 2676 s. 2021. A DRG system is also a case-based provider payment mechanism which groups together inpatient cases with similar clinical characteristics and resource use. DRGs take into account important factors in each episode of care - i.e. all relevant diagnoses and procedures, patient age, patient sex, length of stay, patient disposition, etc., which have a significant impact on the resource intensity, and the corresponding cost. As such, PhilHealth published Circular No. 2022-0016 or the "Governing Policies On Transitioning The Provider Payment Mechanism From All Case Rates To Diagnosis-Related Groups."

The implementation of the DRG system requires transition to full IT-based platforms for electronic claims processing to realize seamless transactions

<!-- page 2 -->
between PhilHealth and all its accredited HFs. Part of this transition is to improve the current system to (a) collect information necessary for DRG grouping, (b) have more robust data validations, and (c) allow the integration of a DRG grouper to the systems of PhilHealth and its accredited/contracted HFs. This enhancement process must be accompanied by rigorous testing to ensure that all features work as needed before the new claims processing and reimbursement system is rolled out to all accredited HFs, and avoid unnecessary disruptions in transactions and service delivery.

### II. OBJECTIVES

This PhilHealth Circular aims to provide guidelines on the implementation of the Shadow Billing of inpatient claims as a mechanism to live-test the PHL-DRG process, in particular the disease grouping validation and claims processing, excluding payments for accredited/contracted HFs and PhilHealth Offices.

### III. SCOPE

This PhilHealth Circular covers the implementation of live-testing of the PHL-DRGs for inpatient services through Shadow Billing among identified PhilHealth-accredited public and private inpatient HFs. This shall be an interim mechanism which shall be done in preparation for a nationwide roll-out of DRGs.

The interim DRG claim form, as detailed in Section V.C of this policy, will be applicable to all inpatient claims by HFs participating in the Shadow Billing of DRGs.

### IV. DEFINITION OF TERMS

A. All Case Rates (ACR) - refer to a fixed rate or amount that PhilHealth will reimburse for a specific illness/case, which shall cover for the fees of health care professionals, and all facility charges including, but not limited to, room and board, diagnostics and laboratories, drugs, medicines, and supplies, operating room fees and procedures, regardless of member category, that are admitted in accredited HFs.

B. Computed age - refers to the admission date minus the birth date of a patient in years and days.

C. Dagger-asterisk codes - refer to diagnosis codes which permit the classification of a disease under two different aspects, i.e. according to its etiology and its manifestation. Dagger codes are primary codes. Frequently, the dagger code is supplemented with the optional asterisk code. Apart from codes marked as dagger codes, each random primary code can be used as an etiology code and combined with an asterisk code. Asterisk codes designate the manifestation of a disease. As additional

<div style="text-align: center;"><img src="main.paddleocr-img/p2_img_in_seal_box_36_1259_185_1552.jpg" alt="Image" width="12%" /></div>

<!-- page 3 -->
codes, they are not used on their own but only as part of a dual encoding in the "dagger and asterisk" system.

D. Diagnosis Codes - refer to alphanumeric codes that represent a disease or diagnosis of a patient. These are coded using the 10th edition of the International Classification of Diseases (ICD-10), taking into consideration the PhilHealth modifications introduced under DOH Department Circular number 2016-0363 entitled "2016 ICD-10 Updates".

E. Diagnosis-Related Groups (DRG) or Case-based Groups (CBG) - refer to a patient classification system which utilizes an algorithm in assigning a case to a specific group by using a special backend system called a grouper. A DRG system classifies hospital cases into groups that are clinically similar and are expected to use similar amounts of hospital resources. When used for payment, the amount per episode of care is fixed for patients within a single DRG category (based on average cost), regardless of the actual cost of care for that individual episode, but varies across DRG.

F. DRG Manual - refers to the definitive guide on the logic underlying the DRG classification framework, with the compendiums of all related diagnosis, procedure, and supporting codes. This will be made available to all HFs and the general public as an educational reference.

G. Grouper - refers to the backend system that shall classify inpatient cases into payment groups based on diagnoses, procedures rendered, patient demographics, and patient disposition (i.e recovered, improved, died, referred, home against medical advice). Each payment group will be identified by a DRG code, which shall be used to determine the corresponding payment.

H. PhilHealth eClaims System - refers to the IT system which PhilHealth uses to collect and process claims submitted by accredited HFs.

I. Philippine Diagnosis-Related Groups (PHL-DRGs) - refer to the local iteration of DRGs which use the Thai DRGs as the template for development.

J. PHL-DRG Seeker - refers to a standalone system to be used as a viewable reference for DRG groupings for inpatient cases.

K. Procedure Codes - refer to a numeric code which represents interventions done on a patient during the course of admission, whether surgical or medical. These are coded using the current relative value scale (RVS) for both ACR and Shadow Billing.

L. Relative value scale (RVS) - refers to a systematic listing and coding of surgical procedures where each procedure is assigned a corresponding Relative Value Unit (RVU). Each procedure or service is identified with a five-digit code. With this coding and recording system, the reporting of

<div style="text-align: center;"><img src="main.paddleocr-img/p3_img_in_seal_box_32_1266_177_1563.jpg" alt="Image" width="12%" /></div>

<!-- page 4 -->
<div style="text-align: center;"><img src="main.paddleocr-img/p4_img_in_seal_box_42_964_195_1264.jpg" alt="Image" width="12%" /></div>


procedures performed by physicians are simplified and accurately identified.

M.Shadow Billing - refers to a process where HFs start case reporting according to the Case-Based Groups (CBG), or DRG system and the respective payment is calculated. During an agreed transition period, the actual payment still follows the previous provider payment method. $ ^{1} $ The detailed process of which shall be described under the policy statements of this PhilHealth Circular.

N. Shadow Billing Sites - Refer to HFs participating in the Shadow Billing of DRGs.

O. Thai DRG Grouper - refers to the software Thailand uses to group patient claims data into a Diagnosis-Related Group. This shall be used as the template for the development of Philippine DRGs.

### V. POLICY STATEMENTS

### A. Grouping of Diagnosis and Procedure Codes

1. PhilHealth, in coordination with medical and surgical specialty societies, shall map current illness (ICD-10) and procedure (Relative Value Scale) codes to corresponding PHL-DRGs derived from the Thai DRG Grouper, following PhilHealth Board Resolution (PBR) No. 2676 s. 2021.

2. PhilHealth shall adopt the grouping algorithm from the Thai DRG Grouper Version 5, as basis for subsequent development of the PHL-DRGs.

3. PhilHealth shall set a baseline for the following components of the DRG system:

a. Base Rate;

b. Relative Weights;

c. Case Mix Index;

d. Weighted Activity Units; and

e. Adjustment Factors

4. An Implementation Manual shall be released to inform and guide accredited HFs on the implementation of PHL-DRGs. This shall indicate specific details on the PHL-DRGs, including the mapped diagnosis and procedure codes, the grouping algorithms, and the other components of the DRG system listed on this PhilHealth Circular.

<!-- page 5 -->
### B. Shadow Billing

1. Shadow billing refers to a mechanism of converting the diagnosis and procedure codes filed by HFs to the PHL-DRGs, where:

a. HFs file claims and be reimbursed using the All Case Rates (ACR) system (See Annex A: Shadow Billing Design).

b. Submitted diagnosis and procedure codes by the health facility shall be converted to their corresponding codes in the PHL-DRGs, through backend processing mechanisms following the mapping algorithm (Annex A).

c. This process of conversion shall inform the case mix of the health facility in relation to the PHL-DRGs, and consequently potential future payouts. It shall also provide practical information on the filing of claims with additional data requirements, and actual grouping of the codes.

2. Shadow billing shall be utilized as an interim mechanism for PhilHealth to determine the system requirements and operationalization considerations of PHL-DRGs for future nationwide implementation.

3. PhilHealth shall strictly document and troubleshoot all bugs and system errors arising from the entirety of the Shadow Billing implementation.

4. The date of commencement of the shadow billing shall be announced through a separate Philhealth Advisory.

### C. PHL-DRG Information Technology (IT) Systems

### 1. Grouper

a. PhilHealth shall develop a PHL-DRG Grouper which shall act as the backend system that will convert each inpatient claim – complete with patient attributes and diagnosis and procedure codes – to its corresponding DRG code.

b. The Grouper shall only convert claims that are compliant with minimum data quality requirements as set by PhilHealth.

c. PhilHealth shall regularly update the PHL-DRG Grouper based on updated algorithms, adjustment factors, and other components of the DRGs.

d. PhilHealth shall utilize standard security measures to protect the PHL-DRG Grouper.

e. The PHL-DRG Grouper shall be used exclusively by PhilHealth.

<div style="text-align: center;"><img src="main.paddleocr-img/p5_img_in_seal_box_65_1203_216_1507.jpg" alt="Image" width="12%" /></div>

<!-- page 6 -->
### 2. PHL-DRG Seeker

a. PhilHealth shall develop a PHL-DRG Seeker which shall act as the front-facing system that HFs may utilize to check the corresponding DRG for each inpatient claim.

b. The PHL-DRG Seeker shall act as a reference platform on the PHL-DRGs for HFs, and will not form part of the claims process of the HFs

c. Once the software is available, the utilization of the PHL-DRG Seeker shall be optional for facilities engaged to implement Shadow Billing.

### 3. Interim Claim Form 5

a. During the period of the Shadow Billing of DRGs, accredited/contracted HFs shall submit an additional interim claim form which contains supplementary data required for DRG grouping during the period. This interim claim form shall be called "Claim Form 5 (CF5)."

b. CF5 shall only be used for the Shadow Billing of DRGs and shall not affect the ACR reimbursements of PhilHealth.

c. HFs that have fully transitioned to DRG payments shall stop using the CF5. For DRG payments, a new claim form called the DRG Form shall be used, in accordance with guidelines that shall be published in a separate PhilHealth Circular.

d. The CF5 shall collect DRG data in addition to current data fields being collected for ACR reimbursement.

d.1. The CF5 shall include additional data entries required for DRG grouping which do not exist in Claim Forms 1 to 4 (Annex B: Claim Form 5)

d.2. The additional data collected through CF5 shall be utilized for backend DRG Grouping. Data entries necessary for DRG grouping which exist in current forms shall be utilized by the Grouper to determine a DRG.

d.3. The CF5 shall be deployed for health facility usage through the eClaims platform.

d.4. Facilities shall ensure that data encoded in the supplementary DRG form are true and correct.

e. All HFs participating in the implementation of the new claim forms (both the DRG claim form, and CF5) shall follow additional coding rules as described in Annex C: Additional coding rules for the Shadow Billing of DRGs. These succeeding revisions of these coding rules shall be released as Annex revisions and shall be announced through PhilHealth advisories.

<div style="text-align: center;"><img src="main.paddleocr-img/p6_img_in_seal_box_72_1191_224_1501.jpg" alt="Image" width="12%" /></div>

<!-- page 7 -->
f. The current versions of Claim Forms and eClaims interface for patient confinement information shall continue to be utilized by HFs implementing the ACR system.

### D. Encoding Rules for CF5

### 1. Diagnosis Codes

a. One (1) primary diagnosis shall be required in a valid ICD-10 diagnosis code. A list of codes acceptable as primary diagnoses are indicated in the DRG Manual's list of acceptable primary diagnosis codes. Any codes succeeding the first shall not be accepted.

b. Any dagger-asterisk codes will be split into two codes, and entered in separate fields, with the dagger code as the primary diagnosis, and the asterisk code as a secondary diagnosis to be inputted in the "SDx1" slot.

c. All secondary diagnoses should be listed as a valid ICD-10 code, per the list of valid diagnosis codes listed in the DRG Manual's list of ICD-10 diagnoses. Any secondary diagnosis that cannot be identified with a valid ICD-10 code will not be considered for classification into payment groups.

d. HFs may encode up to twelve (12) secondary diagnosis codes per inpatient claim. Any succeeding diagnosis codes shall not be accepted.

### 2. Procedure Codes

a. Procedures shall continue to be encoded as RVS codes.

b. Procedures which are performed multiple times in two or more sites shall be encoded with an extension code:

b.1. The extension code shall start with a plus sign (+) succeeding the RVS code.

b.2. A two-digit code shall succeed the plus sign. The first digit shall signify the multiplicity of the procedure (number of sites). The second digit shall signify the ordinal instance of the procedure. Detailed explanations and examples are listed in Annex D: Example for RVS code extensions.

c. All procedures performed in an episode of care shall be entered. HFs may encode up to twenty (20) procedure codes per inpatient claim. Any succeeding procedure codes shall not be accepted.

d. All the RVS codes and their corresponding ICD-9-CM codes that are acceptable as procedure codes shall be included in the DRG Manual, which shall regularly be updated and published in official PhilHealth channels.

<div style="text-align: center;"><img src="main.paddleocr-img/p7_img_in_seal_box_50_1149_205_1458.jpg" alt="Image" width="13%" /></div>

<!-- page 8 -->
### 3. Newborn Data

a. Admission weight shall be required for all newborns aged 0-27 days. HFs shall ensure date and time of birth are accurately encoded in the CF2.

b. Admission weight shall be stated in kilograms, down to one decimal point.

c. Claims for newborns with a computed age of 1 year or above will yield an error in grouping.

### E. Claims Process for Shadow Billing

1. All HFs shall continue to file claims and be paid based on the All Case Rates.

2. All HFs shall submit Claim Form 5 with all inpatient claims. Specific instructions on this process shall be detailed through a PhilHealth advisory.

3. Data validation mechanisms shall be integrated into the eClaims submission platforms of HFs through their respective service providers or in-house developers. These validation mechanisms can be found in Annex E of this PhilHealth Circular.

4. Full electronic submission through PhilHealth's eClaims system must be followed.

a. A data validation mechanism following the additional data points and requirements of the grouping algorithm shall be built into the eClaims system to ensure only good claims are submitted.

b. The eClaims mechanism shall be made compatible with the initial version of PhilHealth's DRG Grouper.

c. The claims submitted through PhilHealth's eClaims system shall feed directly into the DRG grouper.

d. A revised eClaims platform integrating a supplementary DRG form shall be developed for the implementation of Shadow Billing.

### F. Health Facility Engagement for Shadow Billing

1. All accredited inpatient HFs which fully utilize PhilHealth's eClaims system for its claims submissions shall be subject to Shadow Billing for DRGs.

2. All service providers shall be required to enhance their IT systems for the submission of DRG data through the CF5 as detailed in this PhilHealth Circular.

<div style="text-align: center;"><img src="main.paddleocr-img/p8_img_in_seal_box_32_1219_184_1537.jpg" alt="Image" width="12%" /></div>

<!-- page 9 -->
3. All HFs shall enhance their IT systems capacity and ability to encode claims data required by the DRG system. PhilHealth shall release specific requirements and instructions through a PhilHealth Advisory.

4. Participating HFs shall have access to the results of shadow billing implementation specific to their facility, including the conversion of diagnosis and procedure codes to PHL-DRGs, IT system recommendations, casemix data, and other relevant analyses.

5. All HFs may approach the DRG Shadow Billing Help Desk at their respective PhilHealth Regional Office (PRO) for any clarifications regarding Shadow Billing.

### G. Roles and Responsibilities

### 1. PhilHealth Head Office

a. Lead the development of all policies relevant to the implementation of shadow billing of PHL-DRGs;

b. Develop and operationalize the front-end and back-end DRG systems including, but not limited to:

b.1. Enhanced eClaims system

b.2. PHL-DRG Seeker

b.3. PHL-DRG Grouper

b.4. Rate setting protocols

c. Develop, cascade, and maintain DRG IT systems for the implementation of Shadow Billing;

d. Document all implementation issues and best practices regarding the IT platforms utilized in the implementation;

e. Develop an implementation manual for Shadow Billing;

f. Ensure the current diagnosis and procedure coding system is compatible with the DRG system;

g. Develop operational issuances and systems to integrate the submission of the Claim Form 5 in the existing claims process;

h. Assist in the development of the DRG Implementation Manuals;

i. Provide capacity building activities for HFs in relation to Shadow Billing; and

j. Assist HFs by addressing all concerns related to Shadow Billing.

### 2. Clinical Coders

a. Familiarize with coding rules in order to enforce good clinical coding practice across all HFs during the shadow billing period; and

<div style="text-align: center;"><img src="main.paddleocr-img/p9_img_in_seal_box_40_1178_192_1490.jpg" alt="Image" width="12%" /></div>

<!-- page 10 -->
<div style="text-align: center;"><img src="main.paddleocr-img/p10_img_in_image_box_32_740_183_1035.jpg" alt="Image" width="12%" /></div>


b. Assist PhilHealth in cascading and promoting DRG clinical coding practices in order to enable accurate data capture.

### 3. Medical and Surgical Specialty Societies

a. Assist the Standards and Monitoring Department in the mapping of diagnosis and procedure codes;

b. Assist the Standards and Monitoring Department in the development of the grouping algorithms for the DRGs guided by latest approved standard local clinical and surgical practices; and

c. Educate other clinical practitioners and HFs regarding the importance of Shadow Billing and the transition to DRGs and its impact to their respective specialty practices.

4. Service Providers

a. Enhance IT systems to enable submission of the Claim Form 5;

b. Seek certification from PhilHealth for Claim Form 5 submission; and

c. Conduct troubleshooting for HFs experiencing IT issues for Shadow Billing implementation in coordination with PhilHealth.

### H. Monitoring and Evaluation

1. PhilHealth shall monitor and evaluate the implementation of Shadow Billing based on the following components of DRG implementation:

a. Grouping of diagnosis and procedure codes corresponding to the All Case Rates;

b. Case mix of participating HFs;

c. Variation of DRG rates in reference to ACR; and

d. Transmittal of claims from the health facility to PhilHealth.

2. PhilHealth shall conduct a regular review this policy and introduce enhancements as necessary.

### VI. PENALTY CLAUSE

Any violation of this PhilHealth Circular shall be dealt with and penalized in accordance with the pertinent provisions of RA No. 11223 (Universal Health Care Act of 2019) and RA No. 10606 (National Health Insurance Act of 2013), and their respective Implementing Rules and Regulations.

### VII. SEPARABILITY CLAUSE

<!-- page 11 -->
Should any provision of this PhilHealth Circular declared invalid, unconstitutional or unenforceable in whole or part by any competent authority, it shall not affect or invalidate the remaining provisions hereof.

### VIII. REPEALING CLAUSE

PC No. 2023-0014: Implementation of Shadow Billing for the Transition to Diagnosis-Related Groups (DRG) is hereby repealed. All previous issuances that are inconsistent with any provisions of this PhilHealth Circular are hereby amended, modified, or repealed accordingly.

### IX. DATE OF EFFECTIVITY

This PhilHealth Circular shall take effect fifteen (15) days after its publication in the Official Gazette or any newspaper of general circulation. A copy of this PhilHealth Circular shall thereafter be deposited to the Office of the National Administrative Register at the University of the Philippines Law Center.

EMMANUEL R. LEDESMA JR.

President and Chief Executive Officer

Date signed: 13/20/2024

<div style="text-align: center;"><img src="main.paddleocr-img/p11_img_in_seal_box_55_899_208_1202.jpg" alt="Image" width="12%" /></div>

<!-- page 12 -->
Annex A: Shadow Billing Design

Shadow Billing Design

Shadow Billing:

Design

Grouping algorithm for all ICD codes (combinations of main�agnotic categories and procedures)

Corresponding payment rate and group (a.s. to one or more)

Philippine DRG Grouper

"Shadow Bill"

Enhanced eClaims System

ACR 2

ACR 5

PhilHealth Benefit Payment System

ACR 9

Submitted and Validated thru Enhanced eClaims (current eClaims + DRG processing)

Validated Claims

Good claims enter Benefit Payment System

Case rate reimbursed to hospital

Master copy

Page 1 of 1 of Annex A

<!-- page 13 -->
<div style="text-align: center;"><img src="main.paddleocr-img/p13_img_in_seal_box_28_1225_179_1521.jpg" alt="Image" width="12%" /></div>


# Claim Form 5

(The purpose of this form is to illustrate the required data fields. All data shall be collected electronically.)

<div style="text-align: center;"><img src="main.paddleocr-img/p13_img_in_image_box_209_263_917_1373.jpg" alt="Image" width="59%" /></div>



<table border=1 style='margin: auto; word-wrap: break-word;'><tr><td style='text-align: center; word-wrap: break-word;'>Republic of the Philippines
PHILIPPINE HEALTH INSURANCE CORPORATION
☑ Citystate Centre, 709 Shaw Boulevard, Passg City
☐ (02) 844-1744 ☑ www.philhealth.gov.ph
☐ PhilHealthOfficial ☑ teamphilhealth</td><td style='text-align: center; word-wrap: break-word;'>This form may be reproduced
and is NOT FOR SALE</td></tr><tr><td style='text-align: center; word-wrap: break-word;'>Status #</td><td style='text-align: center; word-wrap: break-word;'>(For PhilHealth see only)</td></tr><tr><td colspan="2">IMPORTANT REMINDERS:
• If you are utilizing this form, you are a health facility participating in the�dredow billing of Diagnosis-Related Groups: Please fill up this supplementary form.
• Please be reinitiated that the Health Facility filing file claim shall be reimbursed using All Case Rates.
• PLEASE WRITE IN CAPITAL LETTERS AND CHECK (☑) THE APPROPRIATE BOXES
• This form, together with supporting documents should be filed within thirty (30) calendar days from date of discharge.
• All information required in this form are necessary and claim forms with incomplete information shall not be processed.
• FALSE / EXSTRICT INFORMATION OR MISREPRESENTATION SHALL BE SUBJECT TO CRIMINAL, CIVIL OR ADMINISTRATIVE LIABILITIES.</td></tr></table>

## PART I - DRG Information

<div style="text-align: center;">PART II - CERTIFICATION OF CONSUMPTION OF BENEFITS AND CONSENT TO ACCESS PATIENT RECORDS</div>


## PATIENT CERTIFICATIONS:

1. I hereby consent to the submission and examination of the patient's pertinent medical records for the purpose of verifying the versacity of this claim to effect efficient processing of benefit payment.

Spouse

Child

Parent

Sibling

Others, specify



Reason for signing on behalf of the member-patient (if applicable).

Patient is incapacitated

Other reasons:



<div style="text-align: center;">PART III - CERTIFICATION OF CONSUMPTION OF HEALTH FACILITY</div>



<table border=1 style='margin: auto; word-wrap: break-word;'><tr><td colspan="3">I hereby certify that services rendered were recorded in the patient&#x27;s chart and health facility records and that the herein information given are true and correct.</td></tr><tr><td style='text-align: center; word-wrap: break-word;'>Signature Over Printed Name of Attending Physician</td><td style='text-align: center; word-wrap: break-word;'>Date Signed</td><td style='text-align: center; word-wrap: break-word;'>Official Capacity / Designation</td></tr></table>

Date signed:

<!-- page 14 -->
<div style="text-align: center;"><img src="main.paddleocr-img/p14_img_in_seal_box_16_1293_167_1589.jpg" alt="Image" width="12%" /></div>


## ANNEX C: Additional coding rules for the Shadow Billing of DRGs

The following are additional coding rules which health facilities (HFs) participating in the Shadow Billing of DRGs must follow in order for the grouper to accurately group patient cases. All of the rules listed below shall be required for accomplishing the Claim Form 5 (Annex B).

### 1. Tracheostomy and Mechanical Ventilation

The following is a list of essential procedure codes which the DRG Grouper requires for accurate grouping.

a. Codes for Continuous Invasive Mechanical Ventilator Usage. Due to the lack of RVS codes for these select procedures, HFs must encode the following procedures as ICD9-CM codes:


<table border=1 style='margin: auto; word-wrap: break-word;'><tr><td style='text-align: center; word-wrap: break-word;'>Description</td><td style='text-align: center; word-wrap: break-word;'>ICD9-CM Code</td></tr><tr><td style='text-align: center; word-wrap: break-word;'>Cont mechanical ventilator - unspecified duration</td><td style='text-align: center; word-wrap: break-word;'>96.70</td></tr><tr><td style='text-align: center; word-wrap: break-word;'>Cont mechanical ventilator &lt; 96 hrs</td><td style='text-align: center; word-wrap: break-word;'>96.71</td></tr><tr><td style='text-align: center; word-wrap: break-word;'>Cont mechanical ventilator 96+ hrs</td><td style='text-align: center; word-wrap: break-word;'>96.72</td></tr></table>

### b. Codes for Tracheostomy Procedures (to be encoded as RVS codes):


<table border=1 style='margin: auto; word-wrap: break-word;'><tr><td style='text-align: center; word-wrap: break-word;'>Description</td><td style='text-align: center; word-wrap: break-word;'>RVS Code</td></tr><tr><td style='text-align: center; word-wrap: break-word;'>Tracheostomy, planned</td><td style='text-align: center; word-wrap: break-word;'>31600</td></tr><tr><td style='text-align: center; word-wrap: break-word;'>Tracheostomy, planned under two years</td><td style='text-align: center; word-wrap: break-word;'>31601</td></tr><tr><td style='text-align: center; word-wrap: break-word;'>Tracheostomy, emergency; transtracheal</td><td style='text-align: center; word-wrap: break-word;'>31603</td></tr><tr><td style='text-align: center; word-wrap: break-word;'>Tracheostomy, emergency; cricothyroid membrane</td><td style='text-align: center; word-wrap: break-word;'>31605</td></tr><tr><td style='text-align: center; word-wrap: break-word;'>Tracheostomy, Fenestration procedure with skin flap</td><td style='text-align: center; word-wrap: break-word;'>31610</td></tr></table>

### 2. Parenteral Chemotherapy and Radiotherapy

a. HFs shall encode Z51.1 (ICD 10) as part of the Secondary Diagnosis (SDx) for patients who underwent chemotherapy.

b. HFs shall encode Z51.0 (ICD 10) as part of the SDx for patients who underwent radiotherapy.

c. They shall then encode the appropriate RVS code indicating the specific site of parenteral chemotherapy or radiotherapy administration.

### 3. Obstetric Cases

a. For newborn deliveries, ICD-10 codes O60 to O84 to be encoded as a Primary Diagnosis (PDx) or Secondary Diagnosis (SDx). If the patient case is a non-delivery, these codes must not be utilized.

<!-- page 15 -->
b. For newborn deliveries with other non-delivery ICD-10 codes (non-delivery diagnoses), the delivery code should not be encoded as PDx.

c. Delivery codes shall not be encoded with a PDx of abortion, false labor, antenatal or postpartum care or post abortion care since these diagnoses will not result to a newborn being delivered

d. Delivery Codes used (as PDx or SDx) must be consistent with the procedure codes (RVS).

• The code for Vaginal Delivery (59409, 59411) can only be used with the ICD-10 code for vaginal delivery (O80.0-O80.1, O80.8-O81.5, O83.0-O83.2, O84.0-O84.1)

• The code for Cesarean section (59513, 59514, 59525, 59620) can only be used with the ICD-10 code for Cesarean delivery (O82.0-O82.2, O82.8-O82.9, O84.2)

e. For the Maternity Care Package (MCP01) and Normal Spontaneous Delivery package (NSD01), HFs shall be required to encode the corresponding Primary Diagnosis, Secondary Diagnosis/es, and procedures in Claim Form 5 based on the rules listed above.

### 4. Wound debridement

a. HFs shall encode the following RVS codes for wound debridement:


<table border=1 style='margin: auto; word-wrap: break-word;'><tr><td style='text-align: center; word-wrap: break-word;'>Description</td><td style='text-align: center; word-wrap: break-word;'>RVS Code</td></tr><tr><td style='text-align: center; word-wrap: break-word;'>Debridement of extensive eczematous or infected skin</td><td style='text-align: center; word-wrap: break-word;'>11000</td></tr><tr><td style='text-align: center; word-wrap: break-word;'>Debridement including removal of foreign material associated w/ open fracture(s) and/or dislocation(s); skin and subcutaneous tissues</td><td style='text-align: center; word-wrap: break-word;'>11010</td></tr><tr><td style='text-align: center; word-wrap: break-word;'>Debridement including removal of foreign material associated w/ open fracture(s) and/or dislocation(s); skin, subcutaneous tissue, muscle fascia, and muscle</td><td style='text-align: center; word-wrap: break-word;'>11011</td></tr><tr><td style='text-align: center; word-wrap: break-word;'>Debridement including removal of foreign material associated w/ open fracture(s) and/or dislocation(s); skin, subcutaneous tissue, muscle fascia, muscle, and bone</td><td style='text-align: center; word-wrap: break-word;'>11012</td></tr><tr><td style='text-align: center; word-wrap: break-word;'>Debridement; skin, partial thickness</td><td style='text-align: center; word-wrap: break-word;'>11040</td></tr></table>

<div style="text-align: center;"><img src="main.paddleocr-img/p15_img_in_seal_box_31_1190_183_1488.jpg" alt="Image" width="12%" /></div>

<!-- page 16 -->
<table border=1 style='margin: auto; word-wrap: break-word;'><tr><td style='text-align: center; word-wrap: break-word;'>Description</td><td style='text-align: center; word-wrap: break-word;'>RVS Code</td></tr><tr><td style='text-align: center; word-wrap: break-word;'>Debridement of extensive eczematous or infected skin</td><td style='text-align: center; word-wrap: break-word;'>11000</td></tr><tr><td style='text-align: center; word-wrap: break-word;'>Debridement; skin, full thickness</td><td style='text-align: center; word-wrap: break-word;'>11041</td></tr><tr><td style='text-align: center; word-wrap: break-word;'>Debridement; skin, and subcutaneous tissue</td><td style='text-align: center; word-wrap: break-word;'>11042</td></tr><tr><td style='text-align: center; word-wrap: break-word;'>Debridement; skin, subcutaneous tissue, and muscle</td><td style='text-align: center; word-wrap: break-word;'>11043</td></tr><tr><td style='text-align: center; word-wrap: break-word;'>Debridement; skin, subcutaneous tissue, muscle, and bone</td><td style='text-align: center; word-wrap: break-word;'>11044</td></tr></table>

### 5. Blood Transfusion

a. HFs shall utilize RVS Code 36430 for all inpatient cases with blood transfusion performed during the episode of care.

### 6. Combination procedure codes

HFs shall apply the following rules in filling up CF5:

a. Implantable Cardiac Devices

i. HFs must create a distinction between total system insertion versus replacement of device or revision of electrodes, or removal of device.

ii. Similarly, HFs must make sure the coding of the correct device type, whether it's a cardioverter or a pacemaker. If the device is a pacemaker, encoders must distinguish between single or dual chamber devices.

iii. HFs shall encode the following RVS codes in CF5 to distinguish each device and action:


<table border=1 style='margin: auto; word-wrap: break-word;'><tr><td style='text-align: center; word-wrap: break-word;'>Description</td><td style='text-align: center; word-wrap: break-word;'>RVS Code</td></tr><tr><td style='text-align: center; word-wrap: break-word;'>Cardioverter</td><td style='text-align: center; word-wrap: break-word;'></td></tr><tr><td style='text-align: center; word-wrap: break-word;'>Total system insertion</td><td style='text-align: center; word-wrap: break-word;'>33241</td></tr><tr><td style='text-align: center; word-wrap: break-word;'>Replacement of device or revision of electrodes</td><td style='text-align: center; word-wrap: break-word;'>33245, 33246</td></tr><tr><td style='text-align: center; word-wrap: break-word;'>Removal of device</td><td style='text-align: center; word-wrap: break-word;'>33241, 33243, 33244</td></tr><tr><td style='text-align: center; word-wrap: break-word;'>Pacemaker (Single-chamber)</td><td style='text-align: center; word-wrap: break-word;'></td></tr><tr><td style='text-align: center; word-wrap: break-word;'>Total system insertion</td><td style='text-align: center; word-wrap: break-word;'>33200, 33201, 33212</td></tr><tr><td style='text-align: center; word-wrap: break-word;'>Replacement of device or revision of electrodes</td><td style='text-align: center; word-wrap: break-word;'>33206, 33207</td></tr></table>

<div style="text-align: center;"><img src="main.paddleocr-img/p16_img_in_seal_box_32_1208_184_1506.jpg" alt="Image" width="12%" /></div>

<!-- page 17 -->
<table border=1 style='margin: auto; word-wrap: break-word;'><tr><td style='text-align: center; word-wrap: break-word;'>Removal of device</td><td style='text-align: center; word-wrap: break-word;'>33234</td></tr><tr><td style='text-align: center; word-wrap: break-word;'>Pacemaker (Dual-chamber)</td><td style='text-align: center; word-wrap: break-word;'></td></tr><tr><td style='text-align: center; word-wrap: break-word;'>Total system insertion</td><td style='text-align: center; word-wrap: break-word;'>33213</td></tr><tr><td style='text-align: center; word-wrap: break-word;'>Replacement of device or revision of electrodes</td><td style='text-align: center; word-wrap: break-word;'>33208</td></tr><tr><td style='text-align: center; word-wrap: break-word;'>Removal of device</td><td style='text-align: center; word-wrap: break-word;'>33235</td></tr></table>

### b. Multivessel Percutaneous Transluminal Coronary Angioplasty (PTCA)

i. HFs shall use extension codes for PTCA cases (92982, 92995) to indicate the number of vessels involved in the procedure through extension codes (please see Annex C of this policy).

### c. Multi-Coronary Valve Procedures

i. Hospital encoders shall make sure to distinguish between open and closed valve surgeries. Multi-Coronary Valve Procedures shall only apply to open valve surgeries.

ii. Hospital encoders shall make sure to properly encode multi-coronary valve procedures. The surgery will count as a Multi-Coronary Valve Procedure if one surgery is performed on different valves during a single instance of surgery. Multiple surgeries on the same valve remain as a single coronary valve procedure.

### d. Combination Thoracoabdominal Procedure

i. During instances where both a Thoracic and Abdominal vessel resection occurs, HFs must encode both their respective RVS codes accordingly. Otherwise, the vessel procedure RVS codes can be encoded on its own.


<table border=1 style='margin: auto; word-wrap: break-word;'><tr><td style='text-align: center; word-wrap: break-word;'>Thoracic Vessel Procedures</td><td style='text-align: center; word-wrap: break-word;'>RVS Code</td></tr><tr><td style='text-align: center; word-wrap: break-word;'>Reconstruction of vena cava, any method</td><td style='text-align: center; word-wrap: break-word;'>34502</td></tr><tr><td style='text-align: center; word-wrap: break-word;'>Direct repair of aneurysm, false aneurysm, or excision (partial or total) and graft insertion, w/ or w/o patch graft; for aneurysm and associated occlusive disease, carotid, subclavian artery, by neck incision</td><td style='text-align: center; word-wrap: break-word;'>35001</td></tr><tr><td style='text-align: center; word-wrap: break-word;'>Direct repair of aneurysm, false aneurysm, or excision (partial or total) and graft insertion, w/ or w/o patch graft; for ruptured aneurysm, carotid, subclavian artery, by neck incision</td><td style='text-align: center; word-wrap: break-word;'>35002</td></tr></table>

<div style="text-align: center;"><img src="main.paddleocr-img/p17_img_in_seal_box_29_1218_180_1517.jpg" alt="Image" width="12%" /></div>

<!-- page 18 -->
<table border=1 style='margin: auto; word-wrap: break-word;'><tr><td style='text-align: center; word-wrap: break-word;'>Thoracic Vessel Procedures</td><td style='text-align: center; word-wrap: break-word;'>RVS Code</td></tr><tr><td style='text-align: center; word-wrap: break-word;'>Direct repair of aneurysm, false aneurysm, or excision (partial or total) and graft insertion, w/ or w/o patch graft; for aneurysm, false aneurysm, and associated occlusive disease, innominate, subclavian artery, by thoracic incision</td><td style='text-align: center; word-wrap: break-word;'>35021</td></tr><tr><td style='text-align: center; word-wrap: break-word;'>Direct repair of aneurysm, false aneurysm, or excision (partial or total) and graft insertion, w/ or w/o patch graft; for ruptured aneurysm, innominate, subclavian artery, by thoracic incision n, hypogastric, external)</td><td style='text-align: center; word-wrap: break-word;'>35022</td></tr><tr><td style='text-align: center; word-wrap: break-word;'>Repair blood vessel w/ vein graft; intrathoracic, w/ bypass</td><td style='text-align: center; word-wrap: break-word;'>35241</td></tr><tr><td style='text-align: center; word-wrap: break-word;'>Repair blood vessel w/ vein graft; intrathoracic, w/o bypass</td><td style='text-align: center; word-wrap: break-word;'>35246</td></tr></table>


<table border=1 style='margin: auto; word-wrap: break-word;'><tr><td style='text-align: center; word-wrap: break-word;'>Abdominal Vessel Procedures</td><td style='text-align: center; word-wrap: break-word;'>RVS Code</td></tr><tr><td style='text-align: center; word-wrap: break-word;'>Direct repair of aneurysm, false aneurysm, or excision (partial or total) and graft insertion, w/ or w/o patch graft; for aneurysm, false aneurysm, and associated occlusive disease, abdominal aorta</td><td style='text-align: center; word-wrap: break-word;'>35081</td></tr><tr><td style='text-align: center; word-wrap: break-word;'>Direct repair of aneurysm, false aneurysm, or excision (partial or total) and graft insertion, w/ or w/o patch graft; for ruptured aneurysm, abdominal aorta</td><td style='text-align: center; word-wrap: break-word;'>35082</td></tr><tr><td style='text-align: center; word-wrap: break-word;'>Direct repair of aneurysm, false aneurysm, or excision (partial or total) and graft insertion, w/ or w/o patch graft; for aneurysm, false aneurysm, and associated occlusive disease, abdominal aorta involving visceral vessels (mesenteric, celiac, renal)</td><td style='text-align: center; word-wrap: break-word;'>35091</td></tr><tr><td style='text-align: center; word-wrap: break-word;'>Direct repair of aneurysm, false aneurysm, or excision (partial or total) and graft insertion, w/ or w/o patch graft; for ruptured aneurysm, abdominal aorta involving visceral vessels (mesenteric, celiac, renal)</td><td style='text-align: center; word-wrap: break-word;'>35092</td></tr></table>

<div style="text-align: center;"><img src="main.paddleocr-img/p18_img_in_seal_box_29_1219_181_1520.jpg" alt="Image" width="12%" /></div>

<!-- page 19 -->
<table border=1 style='margin: auto; word-wrap: break-word;'><tr><td style='text-align: center; word-wrap: break-word;'>Abdominal Vessel Procedures</td><td style='text-align: center; word-wrap: break-word;'>RVS Code</td></tr><tr><td style='text-align: center; word-wrap: break-word;'>Direct repair of aneurysm, false aneurysm, or excision (partial or total) and graft insertion, w/ or w/o patch graft; for aneurysm, false aneurysm, and associated occlusive disease, abdominal aorta involving iliac vessels (common, hypogastric, external)</td><td style='text-align: center; word-wrap: break-word;'>35102</td></tr><tr><td style='text-align: center; word-wrap: break-word;'>Direct repair of aneurysm, false aneurysm, or excision (partial or total) and graft insertion, w/ or w/o patch graft; for ruptured aneurysm, abdominal aorta involving iliac vessels (common, hypogastric, external)</td><td style='text-align: center; word-wrap: break-word;'>35103</td></tr></table>

### e. Phacoemulsification and Lens insertion

i. HFs should indicate in the CF5 instances where two separate eye procedures are performed in the same admission in accordance with the rules and guidelines for PhilHealth Cataract pre-surgery authorization. Coding these cases should follow the rules on extension codes as detailed under Annex C.

### 7. Resuscitation Package

HFs which claim the resuscitation package (Poooo) shall be required to encode ICD-10 code I46.o as a secondary diagnosis in Claim Form 5.

### 8. Coding rules for Z benefit package codes

a. During the implementation of the Shadow Billing of DRGs, HFs shall continue to encode the Z benefit package code in the Claim Form 2.

b. HFs shall encode the corresponding Primary Diagnosis, Secondary Diagnosis/es, and Procedure/s in Claim Form 5.

c. HFs may refer to Annex K of PhilHealth Circular 2021-0022 (The Guiding Principles Of The Z Benefits (Revision 1)), and its succeeding revisions for filling up Claim Form 5.

### 9. Coding rules for COVID-19 Packages

a. All HFs shall continue to encode all PhilHealth COVID-19 packages based on the package codes indicated in their corresponding circulars.

b. HFs filing COVID-19 claims are still highly encouraged to submit the Claim Form 5 indicating applicable diagnoses and procedures. Data gathered from these submissions may be used to develop a PHL-DRG for COVID-19.

<div style="text-align: center;"><img src="main.paddleocr-img/p19_img_in_seal_box_60_1209_221_1505.jpg" alt="Image" width="13%" /></div>

<!-- page 20 -->
## Annex D: Example for RVS code extensions

### 1. Model on Philippine RVS procedure with extension codes

The rules on Relative Value Scale (RVS) extension codes were based on the rules developed by Thailand NHSO Manual on Thai DRG Version 5 Volume 1 published in 2011. In the Philippine setting, procedures are encoded as RVS codes in contrast with the Thai DRGs which use ICD-9 CM codes. It is for this reason RVS codes are used in the examples illustrated below.

RVS codes are used in the Philhealth All Case Rates (ACR) system and will be retained in the DRG system. RVS codes are typically a 5-digit numeric code. Since the ICD9-CM procedure codes have an extension code system to indicate the number of sites and multiplicity of procedures done (if applicable), implementing this system of extension codes is necessary for RVS codes as well, as this will have implications in cost weights.

<div style="text-align: center;"><img src="main.paddleocr-img/p20_img_in_image_box_353_590_826_770.jpg" alt="Image" width="39%" /></div>


For RVS codes requiring an extension code, the main 5-digit code will be followed by a “+” sign and then two numbers signifying the following:

a. The first digit after the “+” refers to the number of sites a certain procedure was performed on. For example, debridement of different body sites.

b. The second digit after the "+" refers to the number of times the given procedure was performed in a single episode of care. For example, if a patient had the same procedure performed twice, then the first procedure listed in the record should have the number 1 in the last digit, and the second procedure with the same RVS code should have the code 2. An example of encoding extension codes in a single episode of care is illustrated below.

<div style="text-align: center;">Excisional debridement and skin graft</div>



<table border=1 style='margin: auto; word-wrap: break-word;'><tr><td style='text-align: center; word-wrap: break-word;'>Summary</td><td style='text-align: center; word-wrap: break-word;'>RVS Code</td><td style='text-align: center; word-wrap: break-word;'>Extension Code</td></tr><tr><td style='text-align: center; word-wrap: break-word;'>Excisional debridement, both hands and scalp</td><td style='text-align: center; word-wrap: break-word;'>11041</td><td style='text-align: center; word-wrap: break-word;'>11041+31</td></tr><tr><td style='text-align: center; word-wrap: break-word;'>Excisional debridement, right hand</td><td style='text-align: center; word-wrap: break-word;'>11041</td><td style='text-align: center; word-wrap: break-word;'>11041+12</td></tr><tr><td style='text-align: center; word-wrap: break-word;'>Excisional debridement, scalp</td><td style='text-align: center; word-wrap: break-word;'>11041</td><td style='text-align: center; word-wrap: break-word;'>11041+13</td></tr></table>

<div style="text-align: center;"><img src="main.paddleocr-img/p20_img_in_image_box_69_1159_221_1454.jpg" alt="Image" width="12%" /></div>

<!-- page 21 -->
<table border=1 style='margin: auto; word-wrap: break-word;'><tr><td style='text-align: center; word-wrap: break-word;'>Summary</td><td style='text-align: center; word-wrap: break-word;'>RVS Code</td><td style='text-align: center; word-wrap: break-word;'>Extension Code</td></tr><tr><td style='text-align: center; word-wrap: break-word;'>Skin graft (full thickness), both hands</td><td style='text-align: center; word-wrap: break-word;'>15240</td><td style='text-align: center; word-wrap: break-word;'>15240+21</td></tr><tr><td style='text-align: center; word-wrap: break-word;'>Skin graft (full thickness), scalp</td><td style='text-align: center; word-wrap: break-word;'>15220</td><td style='text-align: center; word-wrap: break-word;'>15220+11</td></tr><tr><td style='text-align: center; word-wrap: break-word;'>Skin graft (full thickness), right hand</td><td style='text-align: center; word-wrap: break-word;'>15240</td><td style='text-align: center; word-wrap: break-word;'>15240+12</td></tr><tr><td style='text-align: center; word-wrap: break-word;'>Skin graft (full thickness), buttock</td><td style='text-align: center; word-wrap: break-word;'>15200</td><td style='text-align: center; word-wrap: break-word;'>15200+11</td></tr></table>

### 2. Other Definitions

a. The extension code is a method to indicate if there is more than one procedure or more than one location. Writing an RVS procedure without extension code signifies only one procedure or first procedure. Any repetition of coding in the same data set will be considered as only one procedure.

11041 means 11041+11

11041, 11041 means 11041+11

b. Number of instances for any code begins with 1 and follows

continuously as 1 -> 2 -> 3 ->...

    code 11041+21, 11041+12, 11041+13 --> correct

    code 11041+11, 11041+12, 11041+14 --> wrong

    code 11041+12, 11041+13 --> wrong

c. In cases of procedures with more than 9 locations for one procedure, the number "9" is used for the first digit after the +

d. In cases of more than 9 procedures, the number 9 is used for the second digit after the +

e. In cases of using an incorrect extension coding, the grouper will be directed to delete the erring extension and default the code to just the 5 digit RVS code.

f. Procedure codes with known extension codes will be prioritized and will demand properly coded extension, otherwise it will be deleted

g. Some RVS codes already equate to procedures complete with their laterality or site multiplicities, these codes will no longer be required to use extension codes and will be accepted as is.

h. The objective of the extension code use is to retain the most complete data when there is more than one unit of the same procedure code in the same admission.

<div style="text-align: center;"><img src="main.paddleocr-img/p21_img_in_seal_box_79_1187_231_1483.jpg" alt="Image" width="12%" /></div>

<!-- page 22 -->
# Annex E: Additional Validation Mechanisms for eClaims

## Additional Validation Mechanisms for eClaims

Claims that fail to follow even one of the rules may lead to errors (DRGs with a relative weight of zero) or warnings (DRGs with a relative weight that does not accurately reflect the patient's case).

## Patient Information

1. Patient "sex" shall have valid entries in the DRG Claim Form.

2. Computed age shall be between 0 days and 124 years.

3. An admission weight below 0.3 kg is considered invalid.

## Confinement Information

1. "Primary diagnosis" shall not be left blank and shall be an acceptable primary diagnosis in the official list of ICD-10 codes in the DRG Manual.

2. The computed age and "sex" of the patient shall be appropriate to the primary and secondary diagnoses, and all listed procedures. The acceptable computed age and "sex" of the patient for each diagnosis and procedure code is also indicated in the DRG Manual's list of diagnoses.

3. All listed Secondary diagnoses shall be part of the list of codes in the Philippine ICD-10 Modifications.

4. There shall be no duplicates among the list of Primary and Secondary diagnoses.

5. All procedure codes listed in the claim form shall be a valid RVS code. All valid codes and corresponding ICD-9 CM counterparts shall be indicated in the DRG Manual.

6. Patient disposition upon discharge shall be filled in accordingly with strictly one entry per patient, and it shall not be left blank.

7. There shall be at least six (6) hours between the patient admission date-time and the discharge date-time for all inpatient cases. This is in line with the Thai DRG grouping logic.

8. If the patient is a newborn (computed age is below 0 years), admission weight (in kilograms) shall be filled in accordingly and not left blank.

9. Laterality shall be indicated for applicable diagnoses, and procedures, based on rules set by PhilHealth.

<div style="text-align: center;"><img src="main.paddleocr-img/p22_img_in_seal_box_43_1179_198_1478.jpg" alt="Image" width="13%" /></div>
