"""
Exact Reconstruction of the Original 1885 Pamphlet ('The Beale Papers', J.B. Ward, Lynchburg).
Extracted directly from the 23 scanned pages of TheBealePapers.pdf:
1. WARD_DOI_WORDS (1,312 words): Exact numbering printed by Ward on pp. 17-20
   (including 'institute a new' at 154-156, counting discrepancies at 240-250, 630-640,
   670-680, and the 10-word jump from duplicated '(480)' on p. 18).
2. CIPHER_1_LINES_1885: The exact 29 lines as printed on p. 21.
3. Full texts of the three letters of Thomas J. Beale (Jan 4, 1822; Jan 5, 1822; May 9, 1822),
   Robert Morriss's statement (pp. 8-9), and J.B. Ward's narrative (pp. 3-13, 17, 20-23).
"""

import re

# Blocks numbered every 10 words as printed on pp. 17-19 of the 1885 pamphlet
WARD_DOI_BLOCKS_1_TO_810 = {
    0: "When in the course of human events it becomes necessary",
    10: "for one people to dissolve the political bands which have",
    20: "connected them with another and to assume among the powers",
    30: "of the earth the separate and equal station to which",
    40: "the laws of nature and of natures God entitle them",
    50: "a decent respect to the opinions of mankind requires that",
    60: "they should declare the causes which impel them to the",
    70: "separation We hold these truths to be self evident that",
    80: "all men are created equal that they are endowed by",
    90: "their Creator with certain inalienable rights that among these are",
    100: "life liberty and the pursuit of happiness that to secure",
    110: "these rights governments are instituted among men deriving their just",
    120: "powers from the consent of the governed that whenever any",
    130: "form of government becomes destructive of these ends it is",
    140: "the right of the people to alter or to abolish",
    150: "it and to institute a new government laying its foundation",
    160: "on such principles and organizing its powers in such form",
    170: "as to them shall seem most likely to effect their",
    180: "safety and happiness Prudence indeed will dictate that governments long",
    190: "established should not be changed for light and transient causes",
    200: "and accordingly all experience hath shown that mankind are now",
    210: "disposed to suffer while evils are sufferable than to right",
    220: "themselves by abolishing the forms to which they are accustomed",
    230: "But when a long train of abuses and usurpations pursuing",
    240: "invariably the same object evinces design to reduce them under",
    250: "absolute despotism it is their right it is their duty",
    260: "to throw off such government and to provide new guards",
    270: "for their future security Such has been the patient sufferance",
    280: "of these colonies and such is now the necessity which",
    290: "constrains them to alter their former systems of government The",
    300: "history of the present King of Great Britain is a",
    310: "history of repeated injuries and usurpations all having in direct",
    320: "object the establishment of an absolute tyranny over these States",
    330: "To prove this let facts be submitted to a candid",
    340: "world He has refused his assent to laws the most",
    350: "wholesome and necessary for the public good He has forbidden",
    360: "his governors to pass laws of immediate and pressing importance",
    370: "unless suspended in their operation till his assent should be",
    380: "obtained and when so suspended he has utterly neglected to",
    390: "attend to them He has refused to pass other laws",
    400: "for the accommodation of large districts of people unless those",
    410: "people would relinquish their right of representation in the legislature",
    420: "a right inestimable to them and formidable to tyrants only",
    430: "He has called together legislative bodies at places unusual uncomfortable",
    440: "and distant from the depositary of their public records for",
    450: "the sole purpose of fatiguing them into compliance with his",
    460: "measures He has dissolved representative houses repeatedly for opposing with",
    470: "manly firmness his invasions on the rights of the people",
    # Note: on p. 18 Ward repeated '(480)' after 'He has refused, for a long time after such dissolutions, (480)'
    480: "to cause others to be elected whereby the legislative powers",
    490: "incapable of annihilation have returned to the people at large",
    500: "for their exercise the State remaining in the mean time",
    510: "exposed to all the danger of invasion from without and",
    520: "convulsions within He has endeavored to prevent the population of",
    530: "these States for that purpose obstructing the laws of naturalization",
    540: "of foreigners refusing to pass others to encourage their migration",
    550: "hither and raising the conditions of new appropriations of lands",
    560: "He has obstructed the administration of justice by refusing his",
    570: "assent to laws for establishing judiciary powers He has made",
    580: "judges dependent on his will alone for the tenure of",
    590: "their offices and the amount and payment of their salaries",
    600: "He has erected a multitude of new offices and sent",
    610: "hither swarms of officers to harass our people and eat",
    620: "out their substance He has kept among us in times",
    630: "of peace standing armies without consent of our legislature He",
    640: "has offered to render the military independent of and superior",
    650: "to the civil power He has combined with others to",
    660: "subject us to a jurisdiction foreign to our constitution and",
    670: "unacknowledged by laws giving his assent to their acts of",
    680: "pretended legislation For quartering large bodies of armed troops among",
    690: "us For protecting them by a mock trial from punishment",
    700: "for any murders which they should commit on the inhabitants",
    710: "of these States For cutting off our trade with all",
    720: "parts of the world For imposing taxes on us without",
    730: "our consent For depriving us in many cases of the",
    740: "benefits of trial by jury For transporting us beyond seas",
    750: "to be tried for pretended offences For abolishing the free",
    760: "system of English laws in a neighboring province establishing therein",
    770: "an arbitrary government and enlarging its boundaries so as to",
    780: "render it at once an example and fit instrument for",
    790: "introducing the same absolute rule in these colonies For taking",
    800: "away our charters abolishing our most valuable laws and altering",
}

WARD_DOI_TAIL_FROM_811 = """
fundamentally the powers of our governments
For suspending our own legislatures and declaring themselves invested with
power to legislate for us in all cases whatsoever
He has abdicated government here by declaring us out of his protection and
waging war against us
He has plundered our seas ravaged our coasts burnt our towns and destroyed
the lives of our people
He is at this time transporting large armies of foreign mercenaries to complete
the works of death desolation and tyranny already begun with circumstances of
cruelty and perfidy scarcely paralleled in the most barbarous ages and totally
unworthy the head of a civilized nation
He has constrained our fellow citizens taken captive on the high seas to bear
arms against their country to become the executioners of their friends and
brethren or to fall themselves by their hands
He has excited domestic insurrections amongst us and has endeavored to bring
on the inhabitants of our frontiers the merciless Indian savages whose
known rule of warfare is an undistinguished destruction of all ages sexes and
conditions
In every stage of these oppressions we have petitioned for redress in the most
humble terms our repeated petitions have been answered only by repeated injury
A prince whose character is thus marked by every act which may define
a tyrant is unfit to be the ruler of a free people
Nor have we been wanting in attention to our British brethren We have
warned them from time to time of attempts made by their legislature to extend
an unwarrantable jurisdiction over us We have reminded them of the circumstances
of our emigration and settlement here We have appealed to their
native justice and magnanimity and we have conjured them by the ties of our
common kindred to disavow these usurpations which would inevitably interrupt
our connection and correspondence They too have been deaf to the voice of
justice and consanguinity
We must therefore acquiesce in the necessity which denounces our separation
and hold them as we hold the rest of mankind enemies in war in peace friends
We therefore the representatives of the United States of America in general
congress assembled appealing to the Supreme Judge of the world for the
rectitude of our intentions do in the name and by the authority of the good
people of these Colonies solemnly publish and declare that these United Colonies
are and of right ought to be free and independent States that they are absolved
from all allegiance to the British crown and that all political connection between
them and the State of Great Britain is and ought to be totally dissolved and
that as free and independent States they have full power to levy war conclude
peace contract alliances establish commerce and to do all other acts and things
which independent States may of right do And for the support of this declaration
with a firm reliance on the protection of Divine Providence we mutually
pledge to each other our lives our fortunes and our sacred honor
""".split()

# Alternative second block for 471..480 (the 10 words between the first and second '(480)')
WARD_SECOND_471_480 = [
    "He", "has", "refused", "for", "a", "long", "time", "after", "such", "dissolutions"
]


def get_ward_doi_words(use_c2_overrides: bool = True, use_second_480_span: bool = False) -> list[str]:
    """
    Return the exact list of 1,312 words (indices 1..1312) from Ward's 1885 pamphlet.
    If use_c2_overrides=True, apply the 3 verified C2 equivalences:
      - 95 -> 'unalienable' ('U', although the 1885 typesetter printed 'inalienable')
      - 811 -> 'yfundamentally' ('Y')
      - 1005 -> 'xhave' ('X')
    """
    words = []
    for base in range(0, 810, 10):
        if base == 470 and use_second_480_span:
            block = list(WARD_SECOND_471_480)
        else:
            block = WARD_DOI_BLOCKS_1_TO_810[base].split()
        assert len(block) == 10, f"Error in block {base}: {len(block)}"
        words.extend(block)
    words.extend(WARD_DOI_TAIL_FROM_811)
    assert len(words) == 1312, f"Unexpected length: {len(words)}"
    if use_c2_overrides:
        words[95 - 1] = "unalienable"
        words[811 - 1] = "yfundamentally"
        words[1005 - 1] = "xhave"
    return words


# The exact 29 lines of Cipher 1 as printed on p. 21 (1885)
CIPHER_1_LINES_1885 = [
    [71, 194, 38, 1701, 89, 76, 11, 83, 1629, 48, 94, 63, 132, 16, 111, 95, 84, 341],
    [975, 14, 40, 64, 27, 81, 139, 213, 63, 90, 1120, 8, 15, 3, 126, 2018, 40, 74],
    [758, 485, 604, 230, 436, 664, 582, 150, 251, 284, 308, 231, 124, 211, 486, 225],
    [401, 370, 11, 101, 305, 139, 189, 17, 33, 88, 208, 193, 145, 1, 94, 73, 416],
    [918, 263, 28, 500, 538, 356, 117, 136, 219, 27, 176, 130, 10, 460, 25, 485, 18],
    [436, 65, 84, 200, 283, 118, 320, 138, 36, 416, 280, 15, 71, 224, 961, 44, 16, 401],
    [39, 88, 61, 304, 12, 21, 24, 283, 134, 92, 63, 246, 486, 682, 7, 219, 184, 360, 780],
    [18, 64, 463, 474, 131, 160, 79, 73, 440, 95, 18, 64, 581, 34, 69, 128, 367, 460, 17],
    [81, 12, 103, 820, 62, 116, 97, 103, 862, 70, 60, 1317, 471, 540, 208, 121, 890],
    [346, 36, 150, 59, 568, 614, 13, 120, 63, 219, 812, 2160, 1780, 99, 35, 18, 21, 136],
    [872, 15, 28, 170, 88, 4, 30, 44, 112, 18, 147, 436, 195, 320, 37, 122, 113, 6, 140],
    [8, 120, 305, 42, 58, 461, 44, 106, 301, 13, 408, 680, 93, 86, 116, 530, 82, 568, 9],
    [102, 38, 416, 89, 71, 216, 728, 965, 818, 2, 38, 121, 195, 14, 326, 148, 234, 18],
    [55, 131, 234, 361, 824, 5, 81, 623, 48, 961, 19, 26, 33, 10, 1101, 365, 92, 88, 181],
    [275, 346, 201, 206, 86, 36, 219, 324, 829, 840, 64, 326, 19, 48, 122, 85, 216, 284],
    [919, 861, 326, 985, 233, 64, 68, 232, 431, 960, 50, 29, 81, 216, 321, 603, 14, 612],
    [81, 360, 36, 51, 62, 194, 78, 60, 200, 314, 676, 112, 4, 28, 18, 61, 136, 247, 819],
    [921, 1060, 464, 895, 10, 6, 66, 119, 38, 41, 49, 602, 423, 962, 302, 294, 875, 78],
    [14, 23, 111, 109, 62, 31, 501, 823, 216, 280, 34, 24, 150, 1000, 162, 286, 19, 21],
    [17, 340, 19, 242, 31, 86, 234, 140, 607, 115, 33, 191, 67, 104, 86, 52, 88, 16, 80],
    [121, 67, 95, 122, 216, 548, 96, 11, 201, 77, 364, 218, 65, 667, 890, 236, 154, 211],
    [10, 98, 34, 119, 56, 216, 119, 71, 218, 1164, 1496, 1817, 51, 39, 210, 36, 3, 19],
    [540, 232, 22, 141, 617, 84, 290, 80, 46, 207, 411, 150, 29, 38, 46, 172, 85, 194],
    [39, 261, 543, 897, 624, 18, 212, 416, 127, 931, 19, 4, 63, 96, 12, 101, 418, 16, 140],
    [230, 460, 538, 19, 27, 88, 612, 1431, 90, 716, 275, 74, 83, 11, 426, 89, 72, 84],
    [1300, 1706, 814, 221, 132, 40, 102, 34, 868, 975, 1101, 84, 16, 79, 23, 16, 81, 122],
    [324, 403, 912, 227, 936, 447, 55, 86, 34, 43, 212, 107, 96, 314, 264, 1065, 323],
    [428, 601, 203, 124, 95, 216, 814, 2906, 654, 820, 2, 301, 112, 176, 213, 71, 87, 96],
    [202, 35, 10, 2, 41, 17, 84, 221, 736, 820, 214, 11, 60, 760],
]

# Beale's letter from St. Louis, May 9th, 1822 (p. 11)
BEALE_LETTER_MAY_9_1822 = """
St. Louis, Mo., May 9th, 1822.
Robt. Morriss, Esq.:
My Esteemed Friend: Ever since leaving my comfortable quarters at your house I have been
journeying to this place, and only succeeded in reaching it yesterday. I have had altogether
a pleasant time, the weather being fine and the atmosphere bracing. I shall remain here a
week or ten days longer, then ho for the plains, to hunt the buffalo and encounter the savage
grizzlies. How long I may be absent I cannot now determine, certainly not less than two years,
perhaps longer.
With regard to the box left in your charge, I have a few words to say, and, if you will permit
me, give you some instructions concerning it. It contains papers vitally affecting the fortunes
of myself and many others engaged in business with me, and in the event of my death, its loss
might be irreparable. You will, therefore, see the necessity of guarding it with vigilance and
care to prevent so great a catastrophe. It also contains some letters addressed to yourself,
and which will be necessary to enlighten you concerning the business in which we are engaged.
Should none of us ever return you will please preserve carefully the box for the period of ten
years from the date of this letter, and if I, or no one with authority from me, during that
time demands its restoration, you will open it, which can be done by removing the lock. You
will find, in addition to the papers addressed to you, other papers which will be unintelligible
without the aid of a key to assist you. Such a key I have left in the hands of a friend in this
place, sealed, addressed to yourself, and endorsed not to be delivered until June, 1832. By
means of this you will understand fully all you will be required to do.
I know you will cheerfully comply with my request, thus adding to the many obligations under
which you have already placed me. In the meantime, should death or sickness happen to you, to
which all are liable, please select from among your friends some one worthy, and to him hand
this letter, and to him delegate your authority. I have been thus particular in my instructions,
in consequence of the somewhat perilous enterprise in which we are engaged, but trust we shall
meet long ere the time expires, and so save you this trouble. Be the result what it may,
however, the game is worth the candle, and we will play it to the end.
With kindest wishes for your most excellent wife, compliments to the ladies, a good word to
enquiring friends, if there be any, and assurances of my highest esteem for yourself, I remain
as ever,
Your sincere friend, T. J. B.
"""

# Beale's main letter from Lynchburg, January 4th, 1822 (pp. 13-16)
BEALE_LETTER_JAN_4_1822 = """
Lynchburg, January 4th, 1822.
My Dear Friend Morriss: You will, doubtless, be surprised when you discover, from a perusal of
this letter, the importance of the trust confided to you, and the confidence reposed in your
honor, by parties whom you have never seen, and whose names even you have never heard. The
reasons are simple and easily told; it was imperative upon us that some one here should be
selected to carry out our wishes in case of accident to ourselves, and your reputation as a man
of the sternest integrity, unblemished honor, and business capacity, influenced them to select
you in place of others better known, but, perhaps, not so reliable as yourself. It was with
this design that I first visited your house, two years since, that I might judge by personal
observation if your reputation was merited. To enable me the better to do so, I remained with
you more than three months, and until I was fully satisfied as to your character. This visit
was made by the request of my associates, and you can judge from their action whether my report
was a favorable one.
I will now give you some idea of the enterprise in which we are engaged, and the duties which
will be required of you in connection therewith; first assuring you, however, that your
compensation for the trouble will be ample, as you have been unanimously made one of our
association, and as such are entitled to share equally with the others.
Some five years since I, in connection with several friends, who, like myself, were fond of
adventure, and if mixed with a little danger all the more acceptable, determined to visit the
great Western plains and enjoy ourselves in hunting buffalo, grizzly bears, and such other game
as the country would afford. This, at that time, was our sole object, and we at once proceeded
to put it in execution. On account of Indians and other dangers incident to such an undertaking,
we determined to raise a party of not less than thirty individuals, of good character and
standing, who would be pleasant companions, and financially able to encounter the expense. With
this object in view, each one of us suggested the matter to his several friends and
acquaintances, and in a few weeks the requisite number had signed the conditions, and were
admitted as members of the party. Some few refused to join with us, being, doubtless, deterred
by the dangers, but such men we did not want, and were glad of their refusal.
The company being formed, we forthwith commenced our preparations, and, early in April, 1817,
left old Virginia for St. Louis, Mo., where we expected to purchase the necessary outfits,
procure a guide and two or three servants, and obtain such information and advice as might be
beneficial hereafter. All was done as intended, and we left St. Louis the 19th May, to be
absent two years, our objective point being Santa Fe, which we intended to reach in the ensuing
Fall, and there establish ourselves in winter quarters.
After leaving St. Louis we were advised by our guide to form a regular military organization,
with a captain, to be elected by the members, to whom should be given sole authority to manage
our affairs, and, in cases of necessity, ensure united action. This was agreed to, and each
member of the party bound himself by a solemn obligation to obey, at all times, the orders of
their captain, or, in the event of refusal, to leave the company at once. This arrangement was
to remain in force for two years, or for the period of our expected absence. Tyranny,
partiality, incompetency, or other improper conduct on the part of the captain, was to be
punished by deposing him from his office, if a majority of the company desired his dismissal.
All this being arranged, and a set of laws framed, by which the conduct of the members was to
be regulated, the election was held, and resulted in choosing me as their leader.
It is not my purpose now to give you details of our wanderings, or of the pleasures or dangers
we encountered. All this I will reserve until we meet again, when it will be a pleasure to
recall incidents that will always be fresh in my memory.
About the first of December we reached our destination, Santa Fe, and prepared for a long and
welcome rest from the fatigues of our journey. Nothing of interest occurred during the winter,
and of this little Mexican town we soon became heartily tired. We longed for the advent of
weather which would enable us to resume our wanderings and our exhilarating pursuits.
Early in March some of the party, to vary the monotony of their lives, determined upon a short
excursion, for the purpose of hunting and examining the country around us. They expected to be
only a few days absent, but days passed into weeks, and weeks into a month or more before we
had any tidings of the party. We had become exceedingly uneasy, and were preparing to send out
scouts to trace them, if possible, when two of the party arrived, and gave an explanation of
their absence. It appears that when they left Santa Fe they pursued a northerly course for some
days, being successful in finding an abundance of game, which they secured, and were on the eve
of returning when they discovered on their left an immense herd of buffaloes, heading for a
valley just perceptible in the distance. They determined to follow them, and secure as many as
possible. Keeping well together, they followed their trail for two weeks or more, securing many
and stampeding the rest.
One day, while following them, the party encamped in a small ravine, some 250 or 300 miles to
the north of Santa Fe, and with their horses tethered, were preparing their evening meal, when
one of the men discovered in a cleft of the rocks something that had the appearance of gold.
Upon showing it to the others it was pronounced to be gold, and much excitement was the natural
consequence. Messengers were at once dispatched to inform me of the facts, and request my
presence with the rest of the party, and with supplies for an indefinite time. All the
pleasures and temptations which had lured them to the plains were now forgotten, and visions of
boundless wealth and future grandeur were the only ideas entertained. Upon reaching the
locality I found all as it had been represented, and the excitement intense. Every one was
diligently at work with such tools and appliances as they had improvised, and quite a little
pile had already accumulated. Though all were at work, there was nothing like order or method
in their plans, and my first efforts were to systematize our operations, and reduce everything
to order. With this object, an agreement was entered into to work in common as joint partners,
the accumulations of each one to be placed in a common receptacle, and each be entitled to an
equal share, whenever he chose to withdraw it, the whole to remain under my charge until some
other disposition of it was agreed upon. Under this arrangement the work progressed favorably
for eighteen months or more, and a great deal of gold had accumulated in my hands, as well as
silver, which had likewise been found. Everything necessary for our purposes and for the
prosecution of the work had been obtained from Santa Fe, and no trouble was experienced in
procuring assistance from the Indians in our labors. Matters went on thus until the summer of
1819, when the question of transferring our wealth to some secure place was frequently
discussed. It was not considered advisable to retain so large an amount in so wild and
dangerous a locality, where its very possession might endanger our lives; and to conceal it
here would avail nothing, as we might at any time be forced to reveal its place of concealment.
We were in a dilemma. Some advised one plan, some another. One recommended Santa Fe as the
safest place to deposit it, while others objected, and advocated its shipment at once to the
States, where it was ultimately bound to go, and where alone it would be safe. The idea seemed
to prevail, and it was doubtless correct, that when outside parties ascertained, as they would
do, that we kept nothing on hand to tempt their cupidity, our lives would be more secure than
at present. It was finally decided that it should be sent to Virginia under my charge, and
securely buried in a cave near Buford's tavern, in the county of Bedford, which all of us had
visited, and which was considered a perfectly safe depository. This was acceptable to all, and
I at once made preparations for my departure. The whole party were to accompany me for the
first five hundred miles, when all but ten would return, these latter to remain with me to the
end of the journey. All was carried out as arranged, and I arrived safely with my charge.
Stopping at Buford's, where we remained for a month, under pretense of hunting, etc., we
visited the cave, and found it unfit for our purpose. It was too frequently visited by the
neighboring farmers, who used it as a receptacle for their sweet potatoes and other vegetables.
We soon selected a better place, and to this the treasure was safely transferred.
Before leaving my companions on the plains it was suggested that, in case of an accident to
ourselves, the treasure so concealed would be lost to their relatives, without some provision
against such a contingency. I was, therefore, instructed to select some perfectly reliable
person, if such an one could be found, who should, in the event of his proving acceptable to
the party, be confided in to carry out their wishes in regard to their respective shares, and
upon my return report whether I had found such a person. It was in accordance with these
instructions that I visited you, made your acquaintance, was satisfied that you would suit us,
and so reported.
On my return I found the work still progressing favorably, and, by making large accessions to
our force of laborers, I was ready to return last Fall with an increased supply of metal, which
came through safely and was deposited with the other. It was at this time I handed you the box,
not disclosing the nature of its contents, but asking you to keep it safely till called for. I
intend writing you, however, from St. Louis, and impress upon you its importance still more
forcibly.
The papers enclosed herewith will be unintelligible without the key, which will reach you in
time, and will be found merely to state the contents of our depository, with its exact
location, and a list of the names of our party, with their places of residence, etc. I thought,
at first, to give you their names in this letter, but reflecting that some one may read the
letter, and thus be enabled to impose upon you by personating some member of the party, have
decided the present plan is best. You will be aware from what I have written, that we are
engaged in a perilous enterprise, one which promises glorious results if successful, but
dangers intervene, and of the end no one can tell. We can only hope for the best, and persevere
until our work is accomplished, and the sum secured for which we are striving.
As ten years must elapse before you will see this letter, you may well conclude by that time
that the worst has happened, and that none of us are to be numbered with the living. In such an
event, you will please visit the place of deposit and secure its contents, which you will
divide into thirty-one equal parts; one of these parts you are to retain as your own, freely
given you for your services. The other shares to be distributed to the parties named in the
accompanying paper. These legacies, so unexpectedly received, will at least serve to recall
names that may still be cherished, though partially forgotten.
In conclusion, my dear friend, I beg that you will not allow any false or idle punctilio to
prevent your receiving and appropriating the portion assigned to yourself. It is a gift not
from myself alone, but from each and every member of our party, and will not be out of
proportion to the services required of you.
I trust, my dear Mr. Morriss, that we may meet many times in the future, but if the Fates
forbid, with my last communication I would assure you of the entire respect and confidence of
Your friend, T. J. B.
"""

# Beale's short note from Lynchburg, Va., January 5th, 1822 (p. 17)
BEALE_LETTER_JAN_5_1822 = """
Lynchburg, Va., January 5th, 1822.
Dear Mr. Morriss. You will find in one of the papers, written in cipher, the names of all my
associates, who are each entitled to an equal part of our treasure, and opposite to the names
of each one will be found the names and residences of the relatives and others, to whom they
devise their respective portions. From this you will be enabled to carry out the wishes of all,
by distributing the portion of each to the parties designated. This will not be difficult, as
their residences are given, and they can easily be found.
"""

# Robert Morriss's statement (pp. 8-9)
MORRISS_STATEMENT_1885 = """
It was in the month of January, 1820, while keeping the Washington Hotel, that I first saw and
became acquainted with Beale. In company with two others, he came to my house seeking
entertainment for himself and friends. Being assured of a comfortable provision for themselves
and their horses, Beale stated his intention of remaining for the winter, should nothing occur
to alter his plans, but that the gentlemen accompanying him would leave in a few days for
Richmond, near which place they resided, and that they were anxious to reach their homes, from
which they had long been absent. They all appeared to be gentlemen, well born, and well
educated, with refined and courteous manners, and with a free and independent air, which
rendered them peculiarly attractive. After remaining a week or ten days, the two left, after
expressions of satisfaction with their visit. Beale, who remained, soon became a favored and
popular guest; his social disposition and friendly demeanor rendered him extremely popular with
every one, particularly the ladies, and a pleasant and friendly intercourse was quickly
established between them.
In person, he was about six feet in height, with jet black eyes and hair of the same color,
worn longer than was the style at that time. His form was symmetrical, and gave evidence of
unusual strength and activity; but his distinguishing feature was a dark and swarthy
complexion, as if much exposure to the sun and weather had thoroughly tanned and discolored
him; this, however, did not detract from his appearance, and I thought him the handsomest man I
had ever seen. Altogether, he was a model of manly beauty, favored by the ladies and envied by
men. To the first he was reverentially tender and polite; to the latter, affable and courteous,
when they kept within bounds, but, if they were supercilious or presuming, the lion was
aroused, and woe to the man who offended him. Instances of this character occurred more than
once while he was my guest, and always resulted in his demanding and receiving an apology. His
character soon became universally known, and he was no longer troubled by impertinence.
Such a man was Thomas J. Beale, as he appeared in 1820, and in his subsequent visit to my
house. He registered simply from Virginia, but I am of the impression he was from some western
portion of the State. Curiously enough, he never adverted to his family or to his antecedents,
nor did I question him concerning them, as I would have done had I dreamed of the interest that
in the future would attach to his name.
He remained with me until about the latter end of the following March, when he left, with the
same friends who first accompanied him to my house, and who had returned some days before.
After this I heard nothing from him until January, 1822, when he once more made his appearance,
the same genial and popular gentleman as before, but, if possible, darker and swarthier than
ever. His welcome was a genuine one, as all were delighted to see him.
In the spring, at about the same time, he again left, but before doing so, handed me this box,
which, as he said, contained papers of value and importance; and which he desired to leave in
my charge until called for hereafter. Of course, I did not decline to receive them, but little
imagined their importance until his letter from St. Louis was received. This letter I carefully
preserved, and it will be given with these papers. The box was of iron, carefully locked, and
of such weight as to render it a safe depository for articles of value. I placed it in a safe
and secure place, where it could not be disturbed until such time as it should be demanded by
its owner. The letter alluded to above was the last communication I ever received from Beale,
and I never saw him again. I can only suppose that he was killed by Indians, afar from his
home, though nothing was heard of his death. His companions, too, must all have shared his
fate, as no one has ever demanded the box or claimed his effects. The box was left in my hands
in the Spring of 1822, and by authority of his letter, I should have examined its contents in
1832, ten years thereafter, having heard nothing from Beale in the meantime; but it was not
until 1845, some twenty-three years after it came into my possession, that I decided upon
opening it. During that year I had the lock broken, and, with the exception of the two letters
addressed to myself, and some old receipts, found only some unintelligible papers, covered with
figures, and totally incomprehensible to me.
According to his letter, these papers convey all the information necessary to find the treasure
he has concealed, and upon you devolves the responsibility of recovering it. Should you succeed
you will be amply compensated for your work, and others near and dear to me will likewise be
benefitted. The end is worth all your exertions, and I have every hope that success will reward
your efforts.
"""

# J.B. Ward's editorial narrative (pp. 3-8, 10, 11-13, 17, 20-23)
WARD_NARRATIVE_1885 = """
The following details of an incident that happened many years ago, but which has lost none of
its interest on that account, are now given to the public for the first time. Until now, for
reasons which will be apparent to every one, all knowledge of this affair was confined to a
very limited circle, to the writer's immediate family, and to one old and valued friend, upon
whose discretion he could always rely; nor was it ever intended that it should travel beyond
that circle; but circumstances over which he has no control, pecuniary embarrassments of a
pressing character, and duty to a dependent family requiring his undivided attention, force him
to abandon a task to which he has devoted the best years of his life, but which seems as far
from accomplishment as at the start. He is, therefore, compelled, however unwillingly, to
relinquish to others the elucidation of the Beale papers, not doubting that of the many who
will give the subject attention, some one, through fortune or accident, will speedily solve
their mystery and secure the prize which has eluded him.
It can be readily imagined that this course was not determined upon all at once; regardless of
the entreaties of his family and the persistent advice of his friend, who were formerly as
sanguine as himself, he stubbornly continued his investigations, until absolute want stared him
in the face and forced him to yield to their persuasions. Having now lost all hope of benefit
from this source himself, he is not unwilling that others may receive it, and only hopes that
the prize may fall to some poor, but honest man, who will use his discovery not solely for the
promotion of his own enjoyment, but for the welfare of others.
Until the writer lost all hope of ultimate success, he toiled faithfully at his work; unlike
any other pursuit with practical and natural results, a charm attended it, independent of the
ultimate benefit he expected, and the possibility of success lent an interest and excitement to
the work not to be resisted. It would be difficult to portray the delight he experienced when
accident revealed to him the explanation of the paper marked 2. Unmeaning, as this had hitherto
been, it was now fully explained, and no difficulty was apprehended in mastering the others;
but this accident, affording so much pleasure at the time, was a most unfortunate one for him,
as it induced him to neglect family, friends, and all legitimate pursuits for what has proved,
so far, the veriest illusion.
It will be seen by a perusal of Mr. Beale's letter to Mr. Morriss that he promised, under
certain contingencies, such as failure to see or communicate with him in a given time, to
furnish a key by which the papers would be fully explained. As the failure to do either
actually occurred, and the promised explanation has never been received, it may possibly remain
in the hands of some relative or friend of Beale's, or some other person engaged in the
enterprise with him. That they would attach no importance to a seemingly unintelligible writing
seems quite natural; but their attention being called to them by the publication of this
narrative, may result in eventually bringing to light the missing paper.
Mr. Beale, who deposited with Mr. Morriss the papers which form the subject of this history, is
described as being a gentleman well educated, evidently of good family, and with popular
manners. What motives could have influenced him and so many others to risk their health and
their lives in such an undertaking, except the natural love of daring adventure, with its
consequent excitement, we can only conjecture. We may suppose, and indeed we have his word for
so doing, that they were infatuated with the dangers, and with the wild and roving character of
their lives, the charms of which lured them farther and farther from civilization, until their
lives were sacrificed to their temerity. This was the opinion of Mr. Morriss, and in this way
only can we account for the fact that the treasure for which they sacrificed so much,
constituting almost fabulous wealth, lies abandoned and unclaimed for more than half a century.
Should any of my readers be more fortunate than myself in discovering its place of concealment,
I shall not only rejoice with them, but feel that I have at least accomplished something in
contributing to the happiness of others.
Robert Morriss, the custodian of the Beale papers, was born in 1778, in the State of Maryland,
but removed at an early age, with his family, to Loudoun county, Va., where, in 1803, he
married Miss Sarah Mitchell, a fine looking and accomplished young lady of that county. In
obtaining such a wife Mr. Morriss was peculiarly fortunate, as her subsequent career fully
demonstrated. As a wife she was without reproach, as a generous and sympathizing woman she was
without an equal; the poor will long remember her charities, and lament the friend they have
lost. Shortly after his removal to Lynchburg, Mr. Morriss engaged in the mercantile business,
and shortly thereafter he became a purchaser and shipper of tobacco to an extent hitherto
unknown in this section. In these pursuits he was eminently successful for several years, and
speedily accumulated a comfortable independence. It was during this period of his success that
he erected the first brick building of which the town could boast, and which still stands on
Main street, a monument to his enterprise. His private residence, the house now owned and
occupied by Max Guggenheimer, Esq., at the head of Main street, I think he also built. There
the most unbounded hospitality reigned, and every facility for enjoyment was furnished. The
elite of the town assembled there more frequently than elsewhere, and there are now living some
whose most pleasant recollections are associated with that period.
The happiness of Mr. Morriss, however, was of short duration, and reverses came when they were
least expected. Heavy purchases of tobacco, at ruinous figures, in anticipation of an upward
market, which visions were never realized, swept from him in a moment the savings of years, and
left him nothing save his honor and the sincere sympathy of the community with which to begin
the battle anew.
It was at this time that Mrs. Morriss exhibited the loveliest traits of her character.
Seemingly unmindful of her condition, with a smiling face and cheering words, she so encouraged
her husband that he became almost reconciled to his fate. Thrown thus upon his own resources,
by the advice of his wife, he leased for a term of years the Washington Hotel, known now as the
Arlington, on Church street, and commenced the business of hotel keeping. His kind disposition,
strict probity, excellent management, and well ordered household, soon rendered him famous as a
host, and his reputation extended even to other States. His was the house par excellence of the
town, and no fashionable assemblages met at any other. Finding, in a few years, that his
experiment was successful and his business remunerative, he removed to the Franklin Hotel, now
the Norvell House, the largest and best arranged in the city. This house he conducted for many
years, enjoying the friendship and countenance of the first men of the country. Amongst his
guests and devoted personal friends Jackson, Clay, Coles, Witcher, Chief Justice Marshall, and
a host of others scarcely less distinguished, might be enumerated.
It was in 1862, the second year of the Confederate war, that Mr. Morriss first intimated the
possession of a secret that was destined to make some persons wealthy. At first he was not very
communicative, nor did I press him to reveal what he seemed to speak of with reluctance; in a
few weeks, however, his mind seemed changed, and he voluntarily proffered his confidence.
Inviting me to his room, with no one to interrupt us, he gave me an outline of the matter,
which soon enlisted my interest and created an intense longing to learn more.
Such, in substance, was the statement of Mr. Morriss in answer to the various interrogations
propounded to him; and finding that I could elicit no further information, I resolved to do the
best I could with the limited means at my disposal. I commenced by reading over and over again
the letters to Mr. Morriss, endeavoring to impress each syllable they contained on my memory,
and to extract from them, if possible, some meaning or allusion that might give, perhaps, a
faint or barely perceptible hint as a guide; no such clue, however, could I find, and where or
how to commence was a problem I found most difficult to solve. To systematize a plan for my
work I arranged the papers in the order of their length, and numbered them, designing to
commence with the first, and devote my whole attention to that until I had either unravelled
its meaning or was convinced of its impossibility, afterwards to take up the others and proceed
as before.
All of this I did in the course of time, but failed so completely that my hopes of solving the
mystery were well nigh abandoned. My thoughts, however, were constantly upon it, and the
figures contained in each paper, in their regular order, were fixed in my memory. My impression
was that each figure represented a letter, but as the numbers so greatly exceeded the letters
of the alphabet, that many different numbers represented the same letter. With this idea, a
test was made of every book I could procure, by numbering its letters and comparing the numbers
with those of the manuscript; all to no purpose, however, until the Declaration of Independence
afforded the clue to one of the papers, and revived all my hopes.
"""


def tokenize_words(text: str, join_apostrophes: bool = True, split_hyphens: bool = True) -> list[str]:
    t = text
    if join_apostrophes:
        t = t.replace("'", "").replace("’", "")
    if split_hyphens:
        t = t.replace("-", " ")
    else:
        t = t.replace("-", "")
    return re.findall(r"[A-Za-z]+", t)
